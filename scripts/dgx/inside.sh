#!/usr/bin/env bash
# Stages of the ban benchmark. Started by scripts/dgx/run.sh (inside the container, CODE=/code)
# or scripts/wsl/run.sh (inside WSL, CODE=<the clone>); not meant to be run by hand.
#   info | test | smoke | train | sample   GPU, as your user
#   judge                                  root (the sandbox drops every program to "nobody")
# Needs COLLAPSE_ROOT (the results folder); CODE and PY default to the container's layout.
# PART is the model family (qwen, the default, or deepseek). RUNS lists the regimes' checkpoints
# as <model>/<ckpt>; for qwen it defaults to the Colab checkpoints (step-000528), for deepseek
# run.sh passes the final checkpoint of each regime trained by the train stage.
set -euo pipefail
CODE=${CODE:-/code}
PY=${PY:-python3}
: "${COLLAPSE_ROOT:?COLLAPSE_ROOT must be set}"
export PYTHONPATH=$CODE/src${PYTHONPATH:+:$PYTHONPATH}
PART=${PART:-qwen}
case "$PART" in qwen|deepseek) ;; *) echo "PART must be qwen or deepseek, not $PART"; exit 2 ;; esac
FAMILY=$PART
REGIMES="$FAMILY.hwide $FAMILY.hnarrow"
if [ "$FAMILY" = qwen ]; then RUNS=${RUNS:-qwen.hwide/step-000528 qwen.hnarrow/step-000528}; else RUNS=${RUNS:-}; fi
SUITES="sban ctl-self ctl-neutral ctl-prefix sban-syn"
say() { echo "[$(date '+%F %T')] $*"; }
gpu_collapse() { "$PY" "$CODE/scripts/dgx/collapse_gpu.py" "$@"; }
collapse() { "$PY" -m collapse.cli "$@"; }
need_runs() {
  set -- $RUNS
  [ $# -eq 2 ] || { echo "the $FAMILY regimes are not all trained (found: ${RUNS:-none}); run the train stage first"; exit 1; }
}

case "${1:-}" in
info)
  "$PY" - <<'PY'
import os, sys, torch
print("python", sys.version.split()[0], "| cpus", os.cpu_count())
print("torch", torch.__version__, "| cuda", torch.cuda.is_available(),
      "|", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "no GPU")
import transformers, vllm
print("transformers", transformers.__version__, "| vllm", vllm.__version__)
PY
  ;;

test)
  # never with a real root set: the tests build their own throwaway roots
  cd "$CODE"
  env -u COLLAPSE_ROOT -u COLLAPSE_CKPT_ROOT "$PY" -m pytest -q -p no:cacheprovider tests
  ;;

smoke)
  # vLLM on this machine, on 3 tasks, in a throwaway root (never --limit/--n on the real root:
  # finished tasks are skipped on resume, so a short run there would be kept).
  # Base, plus every regime checkpoint that exists yet.
  SM=${TMPDIR:-/tmp}/collapse_smoke_$(id -u)
  rm -rf "$SM" && mkdir -p "$SM" && cp -r "$COLLAPSE_ROOT/tasks" "$SM/"
  runs="$FAMILY/base $RUNS"
  for r in $runs; do
    env COLLAPSE_ROOT="$SM" "$PY" "$CODE/scripts/dgx/collapse_gpu.py" sample --suite sban \
      --model "${r%%/*}" --ckpt "${r#*/}" --limit 3 --n 4
  done
  COLLAPSE_ROOT=$SM SMOKE_RUNS="$runs" "$PY" - <<'PY'
import json, os
from pathlib import Path
from collapse import prompts
root = Path(os.environ["COLLAPSE_ROOT"])
tasks = {t["task_id"]: t for t in map(json.loads, open(root / "tasks/sban.jsonl"))}
bad = 0
for run in os.environ["SMOKE_RUNS"].split():
    rows = [json.loads(l) for l in open(root / "runs/sban" / run / "greedy.jsonl")]
    ok = 0
    # byte-level BPE shown raw ('Ġ' for a space, 'Ċ' for a newline): the DeepSeek
    # tokenizer was decoded wrongly, as happened once on Colab
    garbled = sum("Ġ" in r["text"] or "Ċ" in r["text"] for r in rows)
    for r in rows:
        code = prompts.program(tasks[r["task_id"]], r["text"]) or ""
        try:
            compile(code, "<sample>", "exec")
            ok += bool(code.strip())
        except SyntaxError:
            pass
    print(f"{run}: {ok}/{len(rows)} greedy answers are Python that compiles, {garbled} garbled")
    print("  first answer:", rows[0]["text"][:300].replace("\n", "\n  "))
    bad += ok < 2 or garbled > 0
print("prompt head:", prompts.messages(next(iter(tasks.values())))[0]["content"][:200])
raise SystemExit("smoke test failed: answers are not Python programs" if bad else 0)
PY
  rm -rf "$SM"
  say "smoke test passed"
  ;;

train)
  # H-wide and H-narrow SFT from the released weights, with the data and settings the qwen
  # regimes used (tasks/sft_hwide.jsonl, sft_hnarrow.jsonl; default.yaml sft). A run that was
  # cut off resumes from its last checkpoint; a finished one is never trained again.
  [ "$FAMILY" != qwen ] || { echo "the qwen regimes were trained on Colab; nothing to train"; exit 1; }
  for m in $REGIMES; do
    if c=$("$PY" "$CODE/scripts/dgx/final_ckpt.py" "${COLLAPSE_CKPT_ROOT:?}" "$m"); then
      say "$m is trained: $c"
      continue
    fi
    say "train $m on tasks/sft_${m#*.}.jsonl"
    collapse sft --model "$m" --data "${m#*.}"
  done
  say "training done"
  ;;

sample)
  need_runs
  if [ "$FAMILY" = qwen ]; then
  # qwen base on sban: 5 tasks hold 8 samples from an earlier smoke test. Move that run aside
  # (kept under results/_aside/, which git ignores) and sample it again in full.
  "$PY" - <<'PY'
import gzip, json, os, shutil, time
from pathlib import Path
root = Path(os.environ["COLLAPSE_ROOT"])
d = root / "runs/sban/qwen/base"
s = d / "samples.jsonl.gz"
if s.exists() and any(len(json.loads(l)["texts"]) != 64 for l in gzip.open(s, "rt", encoding="utf-8")):
    dest = root / "_aside" / time.strftime("sban_qwen_base_n8_%Y%m%d-%H%M%S")
    dest.parent.mkdir(exist_ok=True)
    shutil.move(str(d), str(dest))
    print(f"moved {d} -> {dest}")
PY
  fi
  # 1) each regime without a ban (256 samples per task, then confidence scores); the qwen
  #    regimes were done on Colab and are skipped
  for r in $RUNS; do
    say "sample py ${r%%/*} ${r#*/}"
    gpu_collapse sample --suite py --model "${r%%/*}" --ckpt "${r#*/}"
    say "score py ${r%%/*} ${r#*/}"
    collapse score --suite py --model "${r%%/*}" --ckpt "${r#*/}"
  done
  # 2) kill check 2, ban leg: every ban suite and control on base and both regimes
  #    (finished runs are skipped)
  for r in "$FAMILY/base" $RUNS; do
    for s in $SUITES; do
      say "sample $s ${r%%/*} ${r#*/}"
      gpu_collapse sample --suite "$s" --model "${r%%/*}" --ckpt "${r#*/}"
    done
  done
  say "sampling done"
  ;;

judge)
  [ "$(id -u)" = 0 ] || { echo "judge must run as root (the sandbox drops programs to nobody)"; exit 1; }
  need_runs
  trap 'chown -R "${HOST_UID:?}:${HOST_GID:?}" "$COLLAPSE_ROOT" || true' EXIT  # hand files back to your user
  for r in $RUNS; do  # each regime without a ban, unless its metrics exist (the qwen ones do)
    [ -f "$COLLAPSE_ROOT/runs/py/$r/metrics.json" ] && continue
    say "judge py ${r%%/*} ${r#*/}"
    collapse judge --suite py --model "${r%%/*}" --ckpt "${r#*/}"
    collapse metrics --suite py --model "${r%%/*}" --ckpt "${r#*/}"
  done
  for r in "$FAMILY/base" $RUNS; do
    for s in $SUITES; do
      say "judge $s ${r%%/*} ${r#*/}"
      collapse judge --suite "$s" --model "${r%%/*}" --ckpt "${r#*/}"
      collapse metrics --suite "$s" --model "${r%%/*}" --ckpt "${r#*/}"
    done
  done
  collapse report
  set -- $RUNS
  pairs=("$1 $2" "$FAMILY/base $1" "$FAMILY/base $2")
  [ "$FAMILY" != qwen ] || pairs+=("qwen/base qwen/step-001119")
  for pair in "${pairs[@]}"; do
    set -- $pair
    "$PY" "$CODE/analysis/regime_bans.py" --root "$COLLAPSE_ROOT" --a "$1" --b "$2" >/dev/null
  done
  say "judging done"
  ;;

*)
  echo "usage: inside.sh info|test|smoke|train|sample|judge"; exit 2 ;;
esac
