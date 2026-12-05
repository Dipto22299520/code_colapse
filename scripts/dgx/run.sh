#!/usr/bin/env bash
# Plan v2 ban benchmark on a DGX Spark (GB10, ARM64), inside NVIDIA's vLLM container:
#   - redo qwen base on sban (5 tasks were sampled by a smoke test with n=8)
#   - kill check 2, ban leg: sban, sban-syn and the three controls on qwen.hwide and qwen.hnarrow
#   - judge, metrics, report, and analysis/regime_bans.py (H-narrow vs H-wide, each vs base)
#
#   bash scripts/dgx/run.sh            every stage: check, test, smoke, sample, judge
#   bash scripts/dgx/run.sh <stage>    one stage
#
# Every stage resumes and skips finished work: after a crash, run the same command again.
# Settings (environment variables):
#   CKPT      folder holding py/qwen.hwide/step-000528 and py/qwen.hnarrow/step-000528
#             (copied from Drive: collapse/ckpt/py/...). Default ~/collapse_ckpt
#   IMAGE     NVIDIA vLLM container. Default: the newest nvcr.io/nvidia/vllm image already on
#             this machine, else nvcr.io/nvidia/vllm:25.09-py3
#   HF_CACHE  cache for the released Qwen weights and compiled kernels. Default ~/.cache/collapse_hf
#   GPU_UTIL  share of the unified memory vLLM may take. Default 0.5
#
# Sampling runs as your user. Judging runs model-written programs, so it runs as root inside a
# container with no network and only this repo mounted (the sandbox drops each program to
# "nobody"); it never runs as your normal user.
set -euo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
CKPT=${CKPT:-$HOME/collapse_ckpt}
HF_CACHE=${HF_CACHE:-$HOME/.cache/collapse_hf}
GPU_UTIL=${GPU_UTIL:-0.5}
TAG=collapse-dgx:latest
REGIMES="qwen.hwide qwen.hnarrow"
RCKPT=step-000528
say() { echo "[$(date '+%F %T')] $*"; }
die() { echo "ERROR: $*" >&2; exit 1; }

check() {
  [ "$(uname -m)" = aarch64 ] || say "warning: this machine is $(uname -m), not aarch64"
  command -v docker >/dev/null || die "docker is not installed"
  docker info >/dev/null 2>&1 || die "this user cannot run docker (ask the admin to add you to the docker group).
Judging must not run outside the container as your normal user."
  nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || die "nvidia-smi failed"
  for m in $REGIMES; do
    d=$CKPT/py/$m/$RCKPT
    [ -f "$d/config.json" ] && ls "$d"/*.safetensors >/dev/null 2>&1 || die "no checkpoint at $d
Copy Drive's collapse/ckpt/py/$m/$RCKPT there (config.json, *.safetensors, tokenizer files, DONE), or set CKPT."
    [ -f "$d/DONE" ] || die "$d has no DONE file. If every file was copied, create it: touch $d/DONE"
  done
  [ -f "$REPO/results/tasks/sban.jsonl" ] || die "no results/tasks in $REPO"
  mkdir -p "$HF_CACHE"
  echo "cpus $(nproc) | $(free -g | awk '/Mem:/ {print "memory " $2 " GB, available " $7 " GB"}')"
  if [ -z "${IMAGE:-}" ]; then
    IMAGE=$(docker images nvcr.io/nvidia/vllm --format '{{.Repository}}:{{.Tag}}' | grep -v '<none>' | sort -V | tail -1 || true)
    IMAGE=${IMAGE:-nvcr.io/nvidia/vllm:25.09-py3}
  fi
  say "building $TAG on $IMAGE (cached after the first time)"
  docker build -q -t "$TAG" --build-arg BASE="$IMAGE" "$REPO/scripts/dgx" >/dev/null \
    || die "image build failed. If $IMAGE does not exist, pick a tag from the NGC catalog (nvcr.io/nvidia/vllm) and set IMAGE=..."
  gpu info
}

gpu() {  # GPU container as your user: writes only results/ and the cache
  docker run --rm --gpus all --ipc=host --ulimit memlock=-1 --ulimit stack=67108864 \
    --user "$(id -u):$(id -g)" -e HOME=/hf/home -e USER=collapse -e LOGNAME=collapse \
    -e HF_HOME=/hf/hub -e XDG_CACHE_HOME=/hf/cache -e GPU_UTIL="$GPU_UTIL" \
    -e COLLAPSE_ROOT=/code/results -e COLLAPSE_CKPT_ROOT=/ckpt -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$REPO":/code:ro -v "$REPO/results":/code/results -v "$CKPT":/ckpt:ro -v "$HF_CACHE":/hf \
    -w /tmp "$TAG" bash /code/scripts/dgx/inside.sh "$@"
}

cpu() {  # judging: root inside, no network, no GPU, no cache or checkpoints mounted
  docker run --rm --network none --security-opt no-new-privileges --pids-limit 8192 --memory 64g \
    -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)" -e MPLCONFIGDIR=/tmp/mpl \
    -e COLLAPSE_ROOT=/code/results -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$REPO":/code:ro -v "$REPO/results":/code/results \
    -w /tmp "$TAG" bash /code/scripts/dgx/inside.sh "$@"
}

summary() {
  say "results:"
  for f in "$REPO"/results/analysis/regime_bans/*.md; do echo "  $f"; done
  echo
  cat "$REPO/results/analysis/regime_bans/qwen.hwide_${RCKPT}__qwen.hnarrow_${RCKPT}.md" || true
  echo
  git -C "$REPO" status --short | head -40
}

case "${1:-all}" in
  check)  check ;;
  test)   check; say "tests"; gpu test ;;
  smoke)  check; say "smoke test"; gpu smoke ;;
  sample) check; gpu sample ;;
  judge)  check; cpu judge; summary ;;
  all)
    check
    say "tests";      gpu test
    say "smoke test"; gpu smoke
    gpu sample
    cpu judge
    summary
    say "all done" ;;
  *) die "usage: bash scripts/dgx/run.sh [check|test|smoke|sample|judge|all]" ;;
esac
