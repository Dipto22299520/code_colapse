#!/usr/bin/env bash
# Plan v2 ban benchmark on a Windows PC with an NVIDIA card, inside WSL2 (Ubuntu 24.04).
# The same work as scripts/dgx/run.sh, without Docker:
#   - redo qwen base on sban (5 tasks were sampled by a smoke test with n=8)
#   - kill check 2, ban leg: sban, sban-syn and the three controls on qwen.hwide and qwen.hnarrow
#   - judge, metrics, report, analysis/regime_bans.py
# Sampling (vLLM) runs as your Linux user. Judging runs as root so the sandbox drops every
# model-written program to "nobody", and only after this script has checked that "nobody"
# can neither read the Windows drives nor start Windows programs.
#
# Run as root from PowerShell; the clone lives in your Linux home:
#   wsl -d Ubuntu-24.04 -u root -- bash /home/<you>/code_colapse/scripts/wsl/run.sh <stage>
# Stages:
#   setup   once: Python with vLLM in /opt/collapse-env, and a hardened /etc/wsl.conf.
#           Then run `wsl --shutdown` in PowerShell so the new settings take effect.
#   check   hardening, GPU, checkpoints, Python
#   all     check, test, smoke, sample, judge (the default)
#   test | smoke | sample | judge   one stage (each resumes and skips finished work)
# Settings (environment variables):
#   CKPT      folder with py/qwen.hwide/step-000528 and py/qwen.hnarrow/step-000528
#             (default: collapse_ckpt in the clone owner's home)
#   GPU_UTIL  share of the card vLLM may take (default: what is free now, minus 2 GB, at most 0.85)
set -euo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
VENV=/opt/collapse-env
SMI=/usr/lib/wsl/lib/nvidia-smi
REGIMES="qwen.hwide qwen.hnarrow"
RCKPT=step-000528
STAGE=${1:-all}
say() { echo "[$(date '+%F %T')] $*"; }
die() { echo "ERROR: $*" >&2; exit 1; }

[ "$(id -u)" = 0 ] || die "run as root: wsl -d <distro> -u root -- bash $REPO/scripts/wsl/run.sh $STAGE"
U=$(stat -c %U "$REPO")
[ "$U" != root ] || die "clone the repo as your normal Linux user (into your home), not as root"
UHOME=$(getent passwd "$U" | cut -d: -f6)
UID_=$(id -u "$U")
GID_=$(id -g "$U")
CKPT=${CKPT:-$UHOME/collapse_ckpt}
LOG=$REPO/run.log
touch "$LOG" && { chown "$U:" "$LOG" 2>/dev/null || true; }
exec > >(tee -a "$LOG") 2>&1

setup() {
  say "packages (a C compiler and Python headers are needed by vLLM's kernel compiler)"
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq python3-venv python3-pip python3-dev build-essential git >/dev/null
  say "Python environment in $VENV (outside home folders, so 'nobody' can start it when judging)"
  [ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q --upgrade pip
  "$VENV/bin/pip" install -q vllm pandas matplotlib pyyaml tqdm pytest
  chmod -R a+rX "$VENV"
  "$VENV/bin/python" -c "import vllm, torch; print('vllm', vllm.__version__, '| torch', torch.__version__)"
  say "hardened /etc/wsl.conf (the old one is kept as /etc/wsl.conf.orig)"
  [ -e /etc/wsl.conf.orig ] || cp /etc/wsl.conf /etc/wsl.conf.orig 2>/dev/null || : > /etc/wsl.conf.orig
  cat > /etc/wsl.conf <<EOF
[boot]
systemd=true

[user]
default=$U

# Hardening for running untrusted model-generated programs (collapse judge):
# Windows drives belong to $U (uid $UID_) with mode 700, so the sandbox's "nobody" user
# cannot read, write or run anything on them. Root and $U still can.
[automount]
options = "uid=$UID_,gid=$GID_,umask=077"

# Linux processes cannot start Windows programs (wsl.exe from Windows still works).
[interop]
enabled = false
appendWindowsPath = false
EOF
  say "setup done. Now run in PowerShell:  wsl --shutdown   and then this script with: check"
}

harden() {  # refuse to judge unless "nobody" is boxed in
  mount | grep ' /mnt/c ' | grep -q 'umask=077' \
    || die "Windows drives are not mounted with umask=077. Run setup, then 'wsl --shutdown' in PowerShell."
  if setpriv --reuid=65534 --regid=65534 --clear-groups ls /mnt/c >/dev/null 2>&1; then
    die "the 'nobody' user can read /mnt/c. Run setup, then 'wsl --shutdown' in PowerShell."
  fi
  local pe=/tmp/collapse_interop_test.exe out
  cp /mnt/c/Windows/System32/cmd.exe "$pe" && chmod 755 "$pe"
  out=$(setpriv --reuid=65534 --regid=65534 --clear-groups timeout 15 "$pe" /c echo COLLAPSE_INTEROP_OPEN 2>&1 | tr -d '\r' || true)
  rm -f "$pe"
  case "$out" in *COLLAPSE_INTEROP_OPEN*)
    die "Linux processes can start Windows programs. Run setup, then 'wsl --shutdown' in PowerShell." ;;
  esac
  say "hardening verified: 'nobody' cannot read the Windows drives or start Windows programs"
}

gpu_util() {
  if [ -z "${GPU_UTIL:-}" ]; then
    read -r total used < <("$SMI" --query-gpu=memory.total,memory.used --format=csv,noheader,nounits | head -1 | tr -d ',')
    GPU_UTIL=$(awk -v t="$total" -v u="$used" 'BEGIN { x = (t - u - 2048) / t; if (x > 0.85) x = 0.85; printf "%.2f", x }')
  fi
  awk -v x="$GPU_UTIL" 'BEGIN { exit !(x >= 0.45) }' \
    || die "only $GPU_UTIL of the GPU memory is free. Close programs using the GPU (games, browsers, video), or set GPU_UTIL."
  say "vLLM may use $GPU_UTIL of the GPU memory"
}

as_user() {  # sampling and tests: your Linux user, clean environment
  runuser -u "$U" -- env -i PATH=/usr/local/bin:/usr/bin:/bin HOME="$UHOME" USER="$U" LOGNAME="$U" LANG=C.UTF-8 \
    CODE="$REPO" PY="$VENV/bin/python" COLLAPSE_ROOT="$REPO/results" COLLAPSE_CKPT_ROOT="$CKPT" \
    GPU_UTIL="$GPU_UTIL" HF_HOME="$UHOME/.cache/huggingface" PYTHONDONTWRITEBYTECODE=1 \
    bash "$REPO/scripts/dgx/inside.sh" "$@"
}

judge() {  # root, after the hardening check; files are handed back to your user at the end
  harden
  env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/root LANG=C.UTF-8 CODE="$REPO" PY="$VENV/bin/python" \
    COLLAPSE_ROOT="$REPO/results" HOST_UID="$UID_" HOST_GID="$GID_" MPLCONFIGDIR=/tmp/collapse_mpl \
    PYTHONDONTWRITEBYTECODE=1 bash "$REPO/scripts/dgx/inside.sh" judge
}

check() {
  harden
  [ -x "$SMI" ] || die "WSL cannot see an NVIDIA GPU. Update the NVIDIA driver in Windows."
  "$SMI" --query-gpu=name,driver_version,memory.total,memory.used --format=csv,noheader
  [ -x "$VENV/bin/python" ] || die "no $VENV: run the setup stage first"
  for m in $REGIMES; do
    d=$CKPT/py/$m/$RCKPT
    [ -f "$d/config.json" ] && ls "$d"/*.safetensors >/dev/null 2>&1 || die "no checkpoint at $d
Copy Drive's collapse/ckpt/py/$m/$RCKPT there (config.json, *.safetensors, tokenizer files, DONE), or set CKPT."
    [ -f "$d/DONE" ] || die "$d has no DONE file. If every file was copied, create it: touch $d/DONE"
  done
  [ -f "$REPO/results/tasks/sban.jsonl" ] || die "no results/tasks in $REPO"
  echo "cpus $(nproc) | $(free -g | awk '/Mem:/ {print "memory " $2 " GB, available " $7 " GB"}')"
  gpu_util
  as_user info
}

summary() {
  say "results:"
  for f in "$REPO"/results/analysis/regime_bans/*.md; do echo "  $f"; done
  echo
  cat "$REPO/results/analysis/regime_bans/qwen.hwide_${RCKPT}__qwen.hnarrow_${RCKPT}.md" || true
  echo
  runuser -u "$U" -- git -C "$REPO" status --short | head -40 || true
}

case "$STAGE" in
  setup)  setup ;;
  check)  check ;;
  test)   check; say "tests"; as_user test ;;
  smoke)  check; say "smoke test"; as_user smoke ;;
  sample) check; as_user sample ;;
  judge)  judge; summary ;;
  all)
    check
    say "tests";      as_user test
    say "smoke test"; as_user smoke
    as_user sample
    judge
    summary
    say "all done" ;;
  *) die "usage: run.sh setup|check|test|smoke|sample|judge|all" ;;
esac
