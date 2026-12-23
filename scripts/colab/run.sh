#!/usr/bin/env bash
# The plan v2 GPU work that is left, on a Colab GPU runtime (L4 24 GB or A100), as root.
# Driven by notebooks/colab_rest.ipynb. Usage: run.sh <stage> [<stage> ...]
#   setup    vLLM 0.34.0 (the version of the PC and 4080 SUPER runs) and test tools, once per runtime
#   check    GPU, CPUs, memory, settings for this card, checkpoints on Drive
#   test     the test suite (CPU, GPU path, and the fork-bomb cap, as root like judging)
#   smoke    3 tasks per model family on a throwaway root
#   train    tune the models that PART needs (fix1, fix2)
#   start    the queue in the background: sampling on the GPU while finished runs are judged
#   follow   show progress until the queue ends (keep this running: Colab stops idle runtimes)
#   status   what is done, running and waiting
#   stop     stop the queue (it resumes with start)
#   save     back up finished runs to Drive, push them to GitHub, pack them in one archive
#            (backup and push also happen after every finished run)
# Jobs: scripts/rest_jobs.sh, the part set by PART (qwen, deepseek, interp or all; default all).
# Finished work is always skipped, so after a reset just start again. Interpolation needs the
# H-wide / H-narrow checkpoints on Drive (collapse/ckpt/py/...). At the end: report and
# analysis/regime_bans.py.
# Model-written programs are judged as root, so the sandbox (src/collapse/execute.py) runs each one
# as "nobody" with a process cap. Judging starts only after checking that "nobody" can read neither
# the results, /root (GitHub token), nor Google Drive.
set -uo pipefail
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
SELF=$REPO/scripts/colab/run.sh
ROOT=$REPO/results
STATE=${STATE:-/content/collapse_state}
DRIVE=${DRIVE:-/content/drive/MyDrive}
BACKUP=${BACKUP:-$DRIVE/collapse_rest}            # finished runs, between sessions
CKPT_SRC=${CKPT_SRC:-$DRIVE/collapse/ckpt}        # where the A100 runs saved the SFT checkpoints
CKPT=${CKPT:-/content/collapse_ckpt}              # links to the two regimes + interpolated weights
SAVE_BRANCH=${SAVE_BRANCH:-colab-rest}
TOKEN=${TOKEN:-/root/.collapse_gh_token}
VLLM_SPEC=${VLLM_SPEC:-vllm==0.34.0}
PY=${PY:-python3}
JUDGE_PY=${JUDGE_PY:-$PY}   # runs every model-written program as nobody, so nobody must be able to start it
CFG=$STATE/colab.yaml
MARK=$STATE/markers
PART=${PART:-all}           # which jobs this machine runs: qwen deepseek interp all (scripts/rest_jobs.sh)
REGIMES="qwen.hwide qwen.hnarrow"
RCKPT=step-000528
. "$REPO/scripts/rest_jobs.sh"
mkdir -p "$STATE" "$MARK"
say() { echo "[$(date '+%F %T')] $*" | tee -a "$STATE/progress.log"; }
die() { say "ERROR: $*"; exit 1; }
show_tail() {  # last lines of a log into the progress log (tqdm bars collapsed)
  tr '\r' '\n' < "$1" | grep -v -E '^\s*$|it/s\]$|s/it\]$' | tail -n "${2:-40}" | sed 's/^/    /' | tee -a "$STATE/progress.log"
}
[ "$(id -u)" = 0 ] || die "run as root (Colab's default)"

cli() {  # collapse on the real root; extra NAME=value words (GPU_UTIL, COLLAPSE_CKPT_ROOT) go first
  env COLLAPSE_ROOT="$ROOT" PYTHONPATH="$REPO/src" PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/collapse_mpl "$@"
}
jobenv() { case "$1" in *.*) echo "COLLAPSE_CKPT_ROOT=$CKPT" ;; esac; }  # regimes: local checkpoint folder

has_ckpts() {
  [ -d "$DRIVE" ] || return 1
  local m; for m in $REGIMES; do [ -f "$CKPT_SRC/py/$m/$RCKPT/DONE" ] || return 1; done
}
enough_ram() { awk '/MemAvailable/ { exit !($2 > 28 * 1024 * 1024) }' /proc/meminfo; }  # interpolation: ~25 GB
jobs_all() {  # this machine's part; interpolation only once check linked the checkpoints (or its runs exist)
  local j all out=""
  all=$(rest_jobs $PART) || die "PART=$PART"
  for j in $all; do
    if [[ $j == *:interp-* ]] && [ ! -L "$CKPT/py/qwen.hwide/$RCKPT" ] \
       && ! compgen -G "$ROOT/runs/py/qwen.hwide/interp-*" >/dev/null; then continue; fi
    out="$out $j"
  done
  echo $out
}
wants_interp() { [[ " $(rest_jobs $PART) " == *:interp-* ]]; }
tasks_file() { [ "$1" = py ] && echo "$ROOT/tasks/eval.jsonl" || echo "$ROOT/tasks/$1.jsonl"; }
is_done() { [ -f "$ROOT/runs/$1/$2/$3/metrics.json" ] && [ -f "$ROOT/runs/$1/$2/$3/judged.jsonl.gz" ]; }

setup() {
  say "installing $VLLM_SPEC (it brings its own torch; a few minutes)"
  pip install -q "$VLLM_SPEC" pytest sqlglot > "$STATE/setup.log" 2>&1 || { show_tail "$STATE/setup.log"; die "pip install failed"; }
  $PY -c "import torch, vllm; assert torch.cuda.is_available(), 'torch cannot use the GPU'; \
print('vllm', vllm.__version__, '| torch', torch.__version__, '|', torch.cuda.get_device_name(0))" \
    || die "vLLM's torch cannot use this GPU (driver too old?). Try VLLM_SPEC=vllm==<older version> bash $SELF setup"
  say "setup done"
}

check() {
  command -v nvidia-smi >/dev/null || die "no GPU: Runtime > Change runtime type > L4 GPU (or A100)"
  $PY -c "import vllm, torch; assert torch.cuda.is_available()" 2>/dev/null || die "run the setup stage first"
  [ -f "$ROOT/tasks/sban.jsonl" ] || die "no results/tasks in $REPO"
  local name mem n w seqs bs
  IFS=, read -r name mem < <(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits | head -1)
  n=$(nproc); w=$(( n > 4 ? n - 2 : 2 ))            # leave two CPUs to vLLM while judging overlaps
  if [ "${mem// /}" -ge 40000 ]; then seqs=1024; bs=32; else seqs=512; bs=16; fi
  cat > "$CFG" <<EOF
# Written by scripts/colab/run.sh for this runtime: $name, ${mem// /} MiB, $n CPUs.
# Only batching and parallelism change; nothing here changes what is computed.
sampling:
  max_num_seqs: $seqs
score:
  batch_size: $bs
exec:
  workers: $w
EOF
  say "GPU $name (${mem// /} MiB) | $n CPUs | $(free -g | awk '/Mem:/ {print $7 " GB RAM available"}') | judging with $w workers | PART=$PART"
  [ -d "$DRIVE" ] || say "Google Drive is not mounted: finished runs are not backed up between sessions"
  if ! wants_interp; then
    :
  elif ! has_ckpts; then
    say "no H-wide/H-narrow checkpoints in $CKPT_SRC/py: interpolation is skipped"
  elif ! enough_ram; then
    say "less than 28 GB of RAM available: interpolation is skipped (pick a High-RAM runtime)"
  else
    local m; for m in $REGIMES; do mkdir -p "$CKPT/py/$m" && ln -sfn "$CKPT_SRC/py/$m/$RCKPT" "$CKPT/py/$m/$RCKPT"; done
    say "H-wide/H-narrow checkpoints found on Drive: interpolation is queued after the other jobs"
  fi
  [ -s "$TOKEN" ] && say "finished runs will be pushed to the $SAVE_BRANCH branch" \
                  || say "no GitHub token: finished runs are not pushed (use the save stage at the end)"
}

nobody_can_list() {  # the sandbox user (nobody, no groups) can list this directory?
  $PY - "$1" <<'PY'
import os, sys
os.setgroups([]); os.setgid(65534); os.setuid(65534)
try:
    os.listdir(sys.argv[1])
except OSError:
    sys.exit(1)
PY
}

sandbox() {  # refuse to judge unless "nobody" is boxed in and the process cap works
  chmod 700 "$REPO" "$STATE" /root; [ -d "$CKPT" ] && chmod 700 "$CKPT"
  nobody_can_list "$ROOT" && die "the sandbox user can read $ROOT"
  nobody_can_list /root && die "the sandbox user can read /root"
  if [ -d "$DRIVE" ] && nobody_can_list "$DRIVE"; then
    die "the sandbox user can read your Google Drive. Unmount it (in the notebook: from google.colab import drive; drive.flush_and_unmount()) and save results with a GitHub token instead"
  fi
  ( cd "$REPO" && env -u COLLAPSE_ROOT -u COLLAPSE_CKPT_ROOT PYTHONPATH="$REPO/src" PYTHONDONTWRITEBYTECODE=1 \
      $JUDGE_PY -m pytest -q -p no:cacheprovider -p no:anyio -k cap tests/test_execute.py ) > "$STATE/cap_test.log" 2>&1
  grep -q '2 passed' "$STATE/cap_test.log" || { show_tail "$STATE/cap_test.log"; die "the sandbox's process cap does not work here"; }
  say "sandbox check passed: nobody cannot read the results, /root or Drive, and the process cap works"
}

tests() {
  say "tests (no real root set; includes the GPU path and, as root, the fork-bomb cap)"
  ( cd "$REPO" && env -u COLLAPSE_ROOT -u COLLAPSE_CKPT_ROOT PYTHONPATH="$REPO/src" PYTHONDONTWRITEBYTECODE=1 \
      $PY -m pytest -q -p no:cacheprovider -p no:anyio tests ) > "$STATE/test.log" 2>&1 \
    || { show_tail "$STATE/test.log" 60; die "tests failed (full log: $STATE/test.log)"; }
  tail -n 1 "$STATE/test.log" | tee -a "$STATE/progress.log"
}

gpu_util() {  # share of the card that is free now, minus 2 GB, at most 0.85
  local total used
  IFS=, read -r total used < <(nvidia-smi --query-gpu=memory.total,memory.used --format=csv,noheader,nounits | head -1)
  GPU_UTIL=$(awk -v t="$total" -v u="$used" 'BEGIN { x = (t - u - 2048) / t; if (x > 0.85) x = 0.85; printf "%.2f", x }')
  awk -v x="$GPU_UTIL" 'BEGIN { exit !(x >= 0.45) }' || { say "ERROR: only $GPU_UTIL of the GPU memory is free"; return 1; }
}

smoke() {  # vLLM + scoring on 3 tasks in a throwaway root (never --limit/--n on the real root)
  [ -f "$CFG" ] || check
  local SM=/tmp/collapse_smoke
  rm -rf $SM && mkdir -p $SM/tasks && cp "$ROOT"/tasks/{eval,sban}.jsonl $SM/tasks/
  gpu_util || die "GPU memory"
  say "smoke test (downloads the Qwen and DeepSeek base models the first time)"
  { cli COLLAPSE_ROOT=$SM GPU_UTIL=$GPU_UTIL $PY "$REPO/scripts/dgx/collapse_gpu.py" sample --config "$CFG" \
        --suite sban --model qwen-pt --ckpt base --limit 3 --n 4 &&
    cli COLLAPSE_ROOT=$SM GPU_UTIL=$GPU_UTIL $PY "$REPO/scripts/dgx/collapse_gpu.py" sample --config "$CFG" \
        --suite py --model deepseek-pt --ckpt base --limit 3 --n 4 &&
    cli COLLAPSE_ROOT=$SM $PY -m collapse.cli score --config "$CFG" --suite py --model deepseek-pt --ckpt base --limit 3
  } > "$STATE/smoke.log" 2>&1 || { show_tail "$STATE/smoke.log"; die "smoke test failed (full log: $STATE/smoke.log)"; }
  cli COLLAPSE_ROOT=$SM $PY - <<'PY' 2>&1 | tee -a "$STATE/progress.log"
import gzip, json, os
from pathlib import Path
from collapse import prompts
root = Path(os.environ["COLLAPSE_ROOT"])
bad = 0
for suite, run in (("sban", "qwen-pt/base"), ("py", "deepseek-pt/base")):
    tasks = {t["task_id"]: t for t in map(json.loads, open(root / "tasks" / ("eval.jsonl" if suite == "py" else f"{suite}.jsonl")))}
    rows = [json.loads(l) for l in open(root / "runs" / suite / run / "greedy.jsonl")]
    ok = 0
    for r in rows:
        code = prompts.program(tasks[r["task_id"]], r["text"]) or ""
        try:
            compile(code, "<s>", "exec"); ok += bool(code.strip())
        except SyntaxError:
            pass
    print(f"    {suite}/{run}: {ok}/{len(rows)} greedy answers compile")
    bad += ok < 2
sc = [json.loads(l) for l in gzip.open(root / "runs/py/deepseek-pt/base/scores.jsonl.gz", "rt")]
print(f"    scores: {len(sc)} tasks")
raise SystemExit(1 if bad or len(sc) != 3 else 0)
PY
  [ "${PIPESTATUS[0]}" = 0 ] || die "smoke check failed"
  rm -rf $SM
  say "smoke test passed"
}

restore() {  # finished runs backed up on Drive in an earlier session
  [ -d "$BACKUP/runs" ] || return 0
  local d rel n=0
  for d in "$BACKUP"/runs/*/*/*; do
    [ -f "$d/metrics.json" ] || continue
    rel=${d#"$BACKUP"/}
    [ -f "$ROOT/$rel/metrics.json" ] && [ -f "$ROOT/$rel/judged.jsonl.gz" ] && continue
    mkdir -p "$ROOT/$rel" && cp -a "$d/." "$ROOT/$rel/" && n=$((n + 1))
  done
  say "restored $n finished runs from Drive ($BACKUP)"
}

push() {  # push <message> <path>...: commit these paths and push to SAVE_BRANCH (needs the token)
  [ -s "$TOKEN" ] || return 0
  local msg=$1 hdr; shift
  mkdir -p "$REPO/colab_logs" && cp "$STATE/progress.log" "$REPO/colab_logs/" && [ -f "$CFG" ] && cp "$CFG" "$REPO/colab_logs/"
  ( cd "$REPO" && git add -- "$@" colab_logs &&
    { git diff --cached --quiet ||
      git -c user.name="collapse colab runner" -c user.email="collapse-colab@users.noreply.github.com" commit -q -m "$msg"; }
  ) >> "$STATE/git.log" 2>&1 || { say "WARNING: git commit failed (see $STATE/git.log)"; return 0; }
  hdr=$(printf 'x-access-token:%s' "$(<"$TOKEN")" | base64 -w0)   # env, not argv: other users can read argv
  if GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0="http.https://github.com/.extraheader" \
     GIT_CONFIG_VALUE_0="AUTHORIZATION: basic $hdr" git -C "$REPO" push -q origin "HEAD:refs/heads/$SAVE_BRANCH" >> "$STATE/git.log" 2>&1
  then say "pushed to $SAVE_BRANCH: $msg"
  else say "WARNING: push to $SAVE_BRANCH failed (see $STATE/git.log); the results are still here and on Drive"
  fi
}

save_run() {  # save_run <suite> <model> <ckpt>: Drive backup + push of one finished run
  local d=runs/$1/$2/$3
  if [ -d "$DRIVE" ]; then
    { mkdir -p "$BACKUP/$d" && cp -a "$ROOT/$d/." "$BACKUP/$d/" && cp "$STATE/progress.log" "$BACKUP/"; } \
      || say "WARNING: Drive backup of $d failed"
  fi
  push "Colab: $1/$2/$3" "results/$d"
}

check_run() {  # check_run <run dir> [tasks file]: no damaged rows (and, with tasks, every task present)
  local out
  out=$($PY "$REPO/scripts/check_run.py" "$1" ${2:+--tasks "$2"} 2>&1) && return 0
  say "ERROR: $out"; return 1
}

gpu_queue() {
  local j s m c d
  for j in $JOBS; do
    IFS=: read -r s m c <<<"$j"
    d=$ROOT/runs/$s/$m/$c
    [ -e "$MARK/gpu.$j" ] && continue
    is_done "$s" "$m" "$c" && { touch "$MARK/gpu.$j"; continue; }
    if [ -d "$d" ]; then check_run "$d" || return 1; fi   # never resume on top of a damaged file
    if [[ $c == interp-* ]] && [ ! -f "$CKPT/py/$m/$c/DONE" ]; then
      say "GPU interpolate H-narrow -> H-wide (alpha 0.25, 0.50, 0.75; CPU, a few minutes)"
      cli COLLAPSE_CKPT_ROOT="$CKPT" $PY -m collapse.cli interpolate --model qwen.hwide --init qwen.hnarrow \
        >> "$STATE/gpu.log" 2>&1 || { say "ERROR: interpolate failed:"; show_tail "$STATE/gpu.log"; return 1; }
    fi
    if [ ! -f "$ROOT/runs/$s/$m/$c/sample_info.json" ]; then
      gpu_util || return 1
      say "GPU sample $s/$m/$c (GPU_UTIL=$GPU_UTIL)"
      cli $(jobenv "$m") GPU_UTIL="$GPU_UTIL" $PY "$REPO/scripts/dgx/collapse_gpu.py" sample --config "$CFG" \
        --suite "$s" --model "$m" --ckpt "$c" >> "$STATE/gpu.log" 2>&1 \
        || { say "ERROR: sample $s/$m/$c failed:"; show_tail "$STATE/gpu.log"; return 1; }
    fi
    if [ "$s" = py ]; then
      say "GPU score $s/$m/$c"
      cli $(jobenv "$m") $PY -m collapse.cli score --config "$CFG" --suite "$s" --model "$m" --ckpt "$c" \
        >> "$STATE/gpu.log" 2>&1 || { say "ERROR: score $s/$m/$c failed:"; show_tail "$STATE/gpu.log"; return 1; }
    fi
    touch "$MARK/gpu.$j"
  done
  say "GPU queue done"
}

cpu_queue() {  # $1 = pid of the GPU queue
  local j s m c
  for j in $JOBS; do
    IFS=: read -r s m c <<<"$j"
    [ -e "$MARK/cpu.$j" ] && continue
    is_done "$s" "$m" "$c" && { touch "$MARK/cpu.$j"; continue; }
    until [ -f "$ROOT/runs/$s/$m/$c/sample_info.json" ]; do
      kill -0 "$1" 2>/dev/null || { say "ERROR: the GPU queue stopped before $s/$m/$c was sampled"; return 1; }
      sleep 60
    done
    check_run "$ROOT/runs/$s/$m/$c" "$(tasks_file "$s")" || return 1
    say "CPU judge $s/$m/$c"
    cli $(jobenv "$m") $JUDGE_PY -m collapse.cli judge --config "$CFG" --suite "$s" --model "$m" --ckpt "$c" \
      > "$STATE/judge_last.log" 2>&1; local rc=$?
    cat "$STATE/judge_last.log" >> "$STATE/cpu.log"
    grep -h '^NOTE' "$STATE/judge_last.log" | while read -r l; do say "    $l"; done
    [ $rc = 0 ] || { say "ERROR: judge $s/$m/$c failed:"; show_tail "$STATE/judge_last.log"; return 1; }
    until [ -e "$MARK/gpu.$j" ]; do  # py: metrics need the scores
      kill -0 "$1" 2>/dev/null || { say "ERROR: the GPU queue stopped before $s/$m/$c was scored"; return 1; }
      sleep 60
    done
    say "CPU metrics $s/$m/$c"
    cli $(jobenv "$m") $PY -m collapse.cli metrics --config "$CFG" --suite "$s" --model "$m" --ckpt "$c" \
      >> "$STATE/cpu.log" 2>&1 || { say "ERROR: metrics $s/$m/$c failed:"; show_tail "$STATE/cpu.log"; return 1; }
    touch "$MARK/cpu.$j"
    save_run "$s" "$m" "$c"
  done
  say "CPU queue done"
}

finish() {
  say "report"
  cli $PY -m collapse.cli report --config "$CFG" >> "$STATE/cpu.log" 2>&1 \
    || { say "ERROR: report failed:"; show_tail "$STATE/cpu.log"; return 1; }
  local pair a b
  for pair in $REST_PAIRS; do
    a=${pair%%:*}; b=${pair#*:}
    [ -f "$ROOT/runs/sban/$a/metrics.json" ] && [ -f "$ROOT/runs/sban/$b/metrics.json" ] || continue
    cli $PY "$REPO/analysis/regime_bans.py" --root "$ROOT" --a "$a" --b "$b" >> "$STATE/cpu.log" 2>&1 \
      || say "WARNING: regime_bans $a $b failed (see $STATE/cpu.log)"
  done
  save
  say "ALL DONE"
}

run() {  # the queue itself (start runs this in the background)
  check && sandbox && restore || exit 1
  JOBS=$(jobs_all)
  say "queue: $(echo $JOBS | wc -w) jobs (finished ones are skipped)"
  gpu_queue & local gp=$!
  trap "kill $gp 2>/dev/null" EXIT   # if the CPU queue stops, stop sampling too (it resumes later)
  cpu_queue $gp; local rc=$?
  wait $gp; local grc=$?
  trap - EXIT
  [ $rc = 0 ] && [ $grc = 0 ] || die "the queue stopped (full logs: $STATE/gpu.log and $STATE/cpu.log). Send the lines above; start again after a fix"
  finish || die "the queue stopped at the report (full log: $STATE/cpu.log)"
}

train() {  # tune the models that this PART's jobs need; finished checkpoints are kept on Drive
  [ -f "$CFG" ] || check
  local j m d c mem bs acc names
  names=$(for j in $(rest_jobs $PART); do IFS=: read -r _ m c <<<"$j"; [[ $m == *.ban* ]] && echo "$m:$c"; done | sort -u)
  [ -n "$names" ] || { say "nothing to train for PART=$PART"; return 0; }
  $PY -c "import bitsandbytes" 2>/dev/null || pip install -q bitsandbytes >> "$STATE/setup.log" 2>&1 || die "pip install bitsandbytes failed"
  # Same optimizer on every card, so that the three models are comparable wherever they are trained.
  mem=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
  if [ "$mem" -ge 40000 ]; then bs=8; acc=2; else bs=2; acc=8; fi
  printf 'sft:\n  optim: adamw8bit\n  batch_size: %s\n  grad_accum: %s\n  checkpoint_fracs: [1.0]\n' $bs $acc > "$STATE/sft.yaml"
  for j in $names; do
    m=${j%%:*}; c=${j#*:}; d=py/$m/$c
    [ -f "$CKPT/$d/DONE" ] && { say "$m is already trained"; continue; }
    if [ -f "$BACKUP/ckpt/$d/DONE" ]; then
      say "restoring $m from Drive"; mkdir -p "$CKPT/$d" && cp -a "$BACKUP/ckpt/$d/." "$CKPT/$d/" || die "restore failed"; continue
    fi
    say "training $m on tasks/sft_${m#*.}.jsonl"
    cli COLLAPSE_CKPT_ROOT="$CKPT" PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True $PY -m collapse.cli sft \
      --config "$STATE/sft.yaml" --model "$m" --data "${m#*.}" 2>&1 | tee "$STATE/sft_$m.log"
    [ "${PIPESTATUS[0]}" = 0 ] || die "training $m failed (full log: $STATE/sft_$m.log)"
    [ -f "$CKPT/$d/DONE" ] || die "training $m ended, but $c is missing: $(ls "$CKPT/py/$m")"
    if [ -d "$DRIVE" ]; then   # DONE last, so that a cut-off copy is never taken for a finished one
      { mkdir -p "$BACKUP/ckpt/$d" && find "$CKPT/$d" -maxdepth 1 -type f ! -name DONE -exec cp {} "$BACKUP/ckpt/$d/" \; &&
        [ "$(stat -c %s "$BACKUP/ckpt/$d/model.safetensors")" = "$(stat -c %s "$CKPT/$d/model.safetensors")" ] &&
        cp "$CKPT/$d/DONE" "$BACKUP/ckpt/$d/"; } || say "WARNING: Drive copy of $m failed"
    fi
    say "trained $m"
  done
}

running() { [ -s "$STATE/run.pid" ] && kill -0 "$(cat "$STATE/run.pid")" 2>/dev/null; }

start() {
  if running; then say "the queue is already running (pid $(cat "$STATE/run.pid"))"; return 0; fi
  setsid nohup bash "$SELF" run > "$STATE/run.out" 2>&1 < /dev/null &
  echo $! > "$STATE/run.pid"
  say "queue started in the background (pid $!)"
}

follow() {
  running || { status; return 0; }
  tail -n 30 -F --pid="$(cat "$STATE/run.pid")" "$STATE/progress.log" 2>/dev/null
  status
}

stop() {
  running && kill -TERM -- "-$(cat "$STATE/run.pid")" 2>/dev/null && say "queue stopped (start resumes it)" || say "not running"
}

status() {
  local j s m c d n total=0 done=0 st
  echo "queue: $(running && echo "running (pid $(cat "$STATE/run.pid"))" || echo "not running")"
  for j in $(jobs_all); do
    IFS=: read -r s m c <<<"$j"; d=$ROOT/runs/$s/$m/$c; total=$((total + 1))
    if is_done "$s" "$m" "$c"; then st=done; done=$((done + 1))
    elif [ -f "$d/sample_info.json" ]; then st="sampled, judging next"
    elif [ -f "$d/samples.jsonl.gz" ]; then
      n=$(zcat "$d/samples.jsonl.gz" 2>/dev/null | wc -l); st="sampling: $n of $(wc -l < "$(tasks_file "$s")") tasks"
    else st=waiting; fi
    printf '  %-36s %s\n' "$s/$m/$c" "$st"
  done
  echo "$done of $total jobs done"
  if [ -f "$STATE/progress.log" ]; then echo "last progress lines:"; tail -n 5 "$STATE/progress.log"; fi
  return 0
}

save() {  # back up every finished run, push them, and pack them into one archive
  local j s m c paths=() out
  for j in $(jobs_all); do
    IFS=: read -r s m c <<<"$j"
    is_done "$s" "$m" "$c" && paths+=("results/runs/$s/$m/$c")
  done
  local d; for d in report analysis; do [ -d "$ROOT/$d" ] && paths+=("results/$d"); done
  [ ${#paths[@]} -gt 0 ] || { say "nothing finished yet"; return 0; }
  if [ -d "$DRIVE" ]; then
    for d in "${paths[@]}"; do mkdir -p "$BACKUP/${d#results/}" && cp -a "$REPO/$d/." "$BACKUP/${d#results/}/"; done
    cp "$STATE/progress.log" "$BACKUP/" 2>/dev/null
  fi
  push "Colab: finished runs, report and logs" "${paths[@]}"
  mkdir -p "$REPO/colab_logs" && cp "$STATE/progress.log" "$REPO/colab_logs/" 2>/dev/null
  out=$([ -d "$DRIVE" ] && echo "$BACKUP" || echo /content)/collapse_rest_results.tar.gz
  tar -czf "$out" -C "$REPO" "${paths[@]}" colab_logs && say "saved ${#paths[@]} finished runs/folders in $out"
}

[ $# -gt 0 ] || set -- status
for stage in "$@"; do
  case "$stage" in
    setup|check|test|smoke|train|start|follow|status|stop|save|run)
      [ "$stage" = test ] && stage=tests
      $stage || exit 1 ;;
    *) die "unknown stage $stage (setup check test smoke train start follow status stop save)" ;;
  esac
done
