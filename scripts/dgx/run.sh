#!/usr/bin/env bash
# Plan v2 ban benchmark on a DGX Spark (GB10, ARM64), inside NVIDIA's vLLM container.
# PART picks the model family:
#   PART=qwen (default)  regimes trained on Colab (CKPT/py/qwen.{hwide,hnarrow}/step-000528):
#                        redo qwen base on sban (5 tasks were sampled by a smoke test with n=8),
#                        then sban, sban-syn and the three controls on qwen.hwide and qwen.hnarrow
#   PART=deepseek        DeepSeek-Coder-1.3B-Instruct: train deepseek.hwide and deepseek.hnarrow
#                        here (same data and settings as qwen), evaluate both without a ban
#                        (256 samples per task, scores), then sban, sban-syn and the three
#                        controls on deepseek base and both regimes
# then judge, metrics, report, and analysis/regime_bans.py (H-narrow vs H-wide, each vs base).
#
#   bash scripts/dgx/run.sh                       every stage: check, test, smoke, train, sample, judge
#   bash scripts/dgx/run.sh rest                  the same without the unit tests
#   bash scripts/dgx/run.sh <stage>               one stage
#   PART=deepseek bash scripts/dgx/run.sh rest    the DeepSeek part
#
# Every stage resumes and skips finished work: after a crash, run the same command again.
# Settings (environment variables):
#   PART      qwen (default) or deepseek
#   CKPT      checkpoint folder, default ~/collapse_ckpt. qwen: must hold
#             py/qwen.hwide/step-000528 and py/qwen.hnarrow/step-000528 (copied from Drive:
#             collapse/ckpt/py/...). deepseek: training writes py/deepseek.{hwide,hnarrow}/ here
#             (6 checkpoints of ~2.7 GB per regime, plus ~11 GB of optimizer state while training)
#   IMAGE     NVIDIA vLLM container. Default: the newest nvcr.io/nvidia/vllm image already on
#             this machine, else nvcr.io/nvidia/vllm:25.09-py3
#   HF_CACHE  cache for the released weights and compiled kernels. Default ~/.cache/collapse_hf
#   GPU_UTIL  share of the unified memory vLLM may take. Default 0.5
#
# Sampling and training run as your user. Judging runs model-written programs, so it runs as
# root inside a container with no network and only this repo mounted (the sandbox drops each
# program to "nobody"); it never runs as your normal user.
set -euo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
PART=${PART:-qwen}
CKPT=${CKPT:-$HOME/collapse_ckpt}
HF_CACHE=${HF_CACHE:-$HOME/.cache/collapse_hf}
GPU_UTIL=${GPU_UTIL:-0.5}
TAG=collapse-dgx:latest
QCKPT=step-000528   # the qwen regimes' final checkpoint (trained on Colab)
say() { echo "[$(date '+%F %T')] $*"; }
die() { echo "ERROR: $*" >&2; exit 1; }
case "$PART" in qwen|deepseek) ;; *) die "PART must be qwen or deepseek, not '$PART'" ;; esac
REGIMES="$PART.hwide $PART.hnarrow"

runs() {  # the regimes' checkpoints as <model>/<ckpt>; for deepseek only those fully trained
  if [ "$PART" = qwen ]; then
    for m in $REGIMES; do printf '%s ' "$m/$QCKPT"; done
  else
    python3 "$REPO/scripts/dgx/final_ckpt.py" "$CKPT" $REGIMES | tr '\n' ' ' || true
  fi
}

need_runs() {
  set -- $(runs)
  [ $# -eq 2 ] || die "the $PART regimes are not both trained yet (found: ${*:-none}).
Train them first: PART=$PART bash scripts/dgx/run.sh train"
}

check() {
  [ "$(uname -m)" = aarch64 ] || say "warning: this machine is $(uname -m), not aarch64"
  command -v docker >/dev/null || die "docker is not installed"
  docker info >/dev/null 2>&1 || die "this user cannot run docker. Add yourself to the docker group once:
  sudo usermod -aG docker \$USER
then run 'newgrp docker' in this shell (or log in again). A tmux session started before that
keeps the old groups: run 'newgrp docker' inside it too.
Judging must not run outside the container as your normal user."
  nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || die "nvidia-smi failed"
  [ -f "$REPO/results/tasks/sban.jsonl" ] || die "no results/tasks in $REPO"
  if [ "$PART" = qwen ]; then
    for m in $REGIMES; do
      d=$CKPT/py/$m/$QCKPT
      [ -f "$d/config.json" ] && ls "$d"/*.safetensors >/dev/null 2>&1 || die "no checkpoint at $d
Copy Drive's collapse/ckpt/py/$m/$QCKPT there (config.json, *.safetensors, tokenizer files, DONE), or set CKPT."
      [ -f "$d/DONE" ] || die "$d has no DONE file. If every file was copied, create it: touch $d/DONE"
    done
  else
    for d in hwide hnarrow; do
      [ -f "$REPO/results/tasks/sft_$d.jsonl" ] || die "no results/tasks/sft_$d.jsonl (training data for $PART.$d)"
    done
    mkdir -p "$CKPT/py" && [ -w "$CKPT/py" ] || die "cannot write checkpoints to $CKPT/py (set CKPT)"
    if [ "$(set -- $(runs); echo $#)" -lt 2 ]; then  # still training: room for checkpoints
      free=$(df -Pk "$CKPT" | awk 'NR==2 {print int($4 / 1048576)}')
      [ "$free" -ge 60 ] || die "training needs ~45 GB in $CKPT; only $free GB free"
    fi
    say "$PART regimes trained so far: $(runs)"
  fi
  mkdir -p "$HF_CACHE"
  echo "part $PART | cpus $(nproc) | $(free -g | awk '/Mem:/ {print "memory " $2 " GB, available " $7 " GB"}')"
  if [ -z "${IMAGE:-}" ]; then
    IMAGE=$(docker images nvcr.io/nvidia/vllm --format '{{.Repository}}:{{.Tag}}' | grep -v '<none>' | sort -V | tail -1 || true)
    IMAGE=${IMAGE:-nvcr.io/nvidia/vllm:25.09-py3}
  fi
  say "building $TAG on $IMAGE (cached after the first time)"
  docker build -q -t "$TAG" --build-arg BASE="$IMAGE" "$REPO/scripts/dgx" >/dev/null \
    || die "image build failed. If $IMAGE does not exist, pick a tag from the NGC catalog (nvcr.io/nvidia/vllm) and set IMAGE=..."
  gpu info
}

gpu() {  # GPU container as your user: writes only results/ and the cache (and CKPT when training)
  # VLLM_ENABLE_V1_MULTIPROCESSING=0 keeps vLLM's engine in-process: forked into its own process
  # it can hang forever in torch inductor's get_system() when compiling a model not yet in the
  # compile cache (a future from a thread that does not survive the fork)
  docker run --rm --gpus all --ipc=host --ulimit memlock=-1 --ulimit stack=67108864 \
    --user "$(id -u):$(id -g)" -e HOME=/hf/home -e USER=collapse -e LOGNAME=collapse \
    -e HF_HOME=/hf/hub -e XDG_CACHE_HOME=/hf/cache -e GPU_UTIL="$GPU_UTIL" \
    -e PART="$PART" -e RUNS="$(runs)" \
    -e COLLAPSE_ROOT=/code/results -e COLLAPSE_CKPT_ROOT=/ckpt -e PYTHONDONTWRITEBYTECODE=1 \
    -e VLLM_ENABLE_V1_MULTIPROCESSING=0 \
    -v "$REPO":/code:ro -v "$REPO/results":/code/results -v "$CKPT":/ckpt:"${CKPT_MODE:-ro}" -v "$HF_CACHE":/hf \
    -w /tmp "$TAG" bash /code/scripts/dgx/inside.sh "$@"
}

cpu() {  # judging: root inside, no network, no GPU, no cache or checkpoints mounted
  docker run --rm --network none --security-opt no-new-privileges --pids-limit 8192 --memory 64g \
    -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)" -e MPLCONFIGDIR=/tmp/mpl \
    -e PART="$PART" -e RUNS="$(runs)" \
    -e COLLAPSE_ROOT=/code/results -e PYTHONDONTWRITEBYTECODE=1 \
    -v "$REPO":/code:ro -v "$REPO/results":/code/results \
    -w /tmp "$TAG" bash /code/scripts/dgx/inside.sh "$@"
}

train() {
  [ "$PART" != qwen ] || die "the qwen regimes were trained on Colab; there is nothing to train for PART=qwen"
  say "train $REGIMES"
  CKPT_MODE=rw gpu train
}

summary() {
  say "results:"
  for f in "$REPO"/results/analysis/regime_bans/*.md; do echo "  $f"; done
  echo
  set -- $(runs)
  cat "$REPO/results/analysis/regime_bans/${1//\//_}__${2//\//_}.md" || true
  echo
  git -C "$REPO" status --short | head -40
}

stage=${1:-all}
case "$stage" in
  check)  check ;;
  test)   check; say "tests"; gpu test ;;
  smoke)  check; say "smoke test"; gpu smoke ;;
  train)  check; train ;;
  sample) check; need_runs; gpu sample ;;
  judge)  check; need_runs; cpu judge; summary ;;
  all|rest)
    check
    [ "$stage" = rest ] || { say "tests"; gpu test; }
    say "smoke test"; gpu smoke
    if [ "$PART" != qwen ]; then
      train
      say "smoke test on the trained checkpoints"; gpu smoke
    fi
    need_runs
    gpu sample
    cpu judge
    summary
    say "all done" ;;
  *) die "usage: [PART=qwen|deepseek] bash scripts/dgx/run.sh [check|test|smoke|train|sample|judge|rest|all]" ;;
esac
