#!/usr/bin/env bash
# Stages of the ban benchmark. Started by scripts/dgx/run.sh (inside the container, CODE=/code)
# or scripts/wsl/run.sh (inside WSL, CODE=<the clone>); not meant to be run by hand.
#   info | test | smoke | sample   GPU, as your user
#   judge                          root (the sandbox drops every program to "nobody")
# Needs COLLAPSE_ROOT (the results folder); CODE and PY default to the container's layout.
set -euo pipefail
CODE=${CODE:-/code}
PY=${PY:-python3}
: "${COLLAPSE_ROOT:?COLLAPSE_ROOT must be set}"
export PYTHONPATH=$CODE/src${PYTHONPATH:+:$PYTHONPATH}
REGIMES="qwen.hwide qwen.hnarrow"
RCKPT=step-000528
SUITES="sban ctl-self ctl-neutral ctl-prefix sban-syn"
say() { echo "[$(date '+%F %T')] $*"; }
gpu_collapse() { "$PY" "$CODE/scripts/dgx/collapse_gpu.py" "$@"; }
collapse() { "$PY" -m collapse.cli "$@"; }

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
  # finished tasks are skipped on resume, so a short run there would be kept)
  SM=${TMPDIR:-/tmp}/collapse_smoke_$(id -u)
  rm -rf "$SM" && mkdir -p "$SM" && cp -r "$COLLAPSE_ROOT/tasks" "$SM/"
  env COLLAPSE_ROOT="$SM" "$PY" "$CODE/scripts/dgx/collapse_gpu.py" sample --suite sban --model qwen --ckpt base --limit 3 --n 4
  env COLLAPSE_ROOT="$SM" "$PY" "$CODE/scripts/dgx/collapse_gpu.py" sample --suite sban --model qwen.hwide --ckpt "$RCKPT" --limit 3 --n 4
  COLLAPSE_ROOT=$SM "$PY" - <<'PY'
import json, os
from pathlib import Path
from collapse import prompts
root = Path(os.environ["COLLAPSE_ROOT"])
tasks = {t["task_id"]: t for t in map(json.loads, open(root / "tasks/sban.jsonl"))}
bad = 0
for run in ("qwen/base", "qwen.hwide/step-000528"):
    rows = [json.loads(l) for l in open(root / "runs/sban" / run / "greedy.jsonl")]
    ok = 0
    for r in rows:
        code = prompts.program(tasks[r["task_id"]], r["text"]) or ""
        try:
            compile(code, "<sample>", "exec")
            ok += bool(code.strip())
        except SyntaxError:
            pass
    print(f"{run}: {ok}/{len(rows)} greedy answers are Python that compiles")
    print("  first answer:", rows[0]["text"][:300].replace("\n", "\n  "))
    bad += ok < 2
print("prompt head:", prompts.messages(next(iter(tasks.values())))[0]["content"][:200])
raise SystemExit("smoke test failed: answers are not Python programs" if bad else 0)
PY
  rm -rf "$SM"
  say "smoke test passed"
  ;;

sample)
  # 1) qwen base on sban: 5 tasks hold 8 samples from an earlier smoke test. Move that run aside
  #    (kept under results/_aside/, which git ignores) and sample it again in full.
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
  say "sample sban qwen base"
  gpu_collapse sample --suite sban --model qwen --ckpt base
  # 2) kill check 2, ban leg: every ban suite and control on H-wide and H-narrow
  for m in $REGIMES; do
    for s in $SUITES; do
      say "sample $s $m $RCKPT"
      gpu_collapse sample --suite "$s" --model "$m" --ckpt "$RCKPT"
    done
  done
  say "sampling done"
  ;;

judge)
  [ "$(id -u)" = 0 ] || { echo "judge must run as root (the sandbox drops programs to nobody)"; exit 1; }
  trap 'chown -R "${HOST_UID:?}:${HOST_GID:?}" "$COLLAPSE_ROOT" || true' EXIT  # hand files back to your user
  runs="sban:qwen:base"
  for m in $REGIMES; do for s in $SUITES; do runs="$runs $s:$m:$RCKPT"; done; done
  for r in $runs; do
    IFS=: read -r s m c <<<"$r"
    say "judge $s $m $c"
    collapse judge --suite "$s" --model "$m" --ckpt "$c"
    collapse metrics --suite "$s" --model "$m" --ckpt "$c"
  done
  collapse report
  for pair in "qwen.hwide/$RCKPT qwen.hnarrow/$RCKPT" "qwen/base qwen.hwide/$RCKPT" \
              "qwen/base qwen.hnarrow/$RCKPT" "qwen/base qwen/step-001119"; do
    set -- $pair
    "$PY" "$CODE/analysis/regime_bans.py" --root "$COLLAPSE_ROOT" --a "$1" --b "$2" >/dev/null
  done
  say "judging done"
  ;;

*)
  echo "usage: inside.sh info|test|smoke|sample|judge"; exit 2 ;;
esac
