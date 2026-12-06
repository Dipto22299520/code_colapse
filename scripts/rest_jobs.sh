# The plan v2 GPU jobs left after kill checks 1 and 2, as <suite>:<model>:<ckpt>.
# Sourced by scripts/colab/run.sh and scripts/dgx/inside.sh, so every machine runs the same list.
#   rest_jobs [part ...]   part = qwen | deepseek | interp | all (default all)
#     qwen      ban benchmark (sban, ctl-self, ctl-neutral, ctl-prefix, sban-syn) on qwen-pt, qwen-cp
#     deepseek  py eval (n=256, scored) of deepseek-pt, deepseek-cp; ban benchmark on deepseek,
#               deepseek-pt, deepseek-cp
#     interp    py eval of H-narrow -> H-wide interpolations (alpha 0.25, 0.50, 0.75); needs the
#               qwen.hwide and qwen.hnarrow step-000528 checkpoints
# Parts can be split across machines: each job writes only its own runs/<suite>/<model>/<ckpt>.
REST_BAN="sban ctl-self ctl-neutral ctl-prefix sban-syn"
REST_INTERP="py:qwen.hwide:interp-0.25 py:qwen.hwide:interp-0.50 py:qwen.hwide:interp-0.75"

rest_jobs() {
  local p m s out=""
  for p in ${@:-all}; do
    case "$p" in qwen|deepseek|interp|all) ;; *) echo "unknown part: $p (qwen, deepseek, interp, all)" >&2; return 1 ;; esac
    if [ "$p" = qwen ] || [ "$p" = all ]; then
      for m in qwen-pt qwen-cp; do for s in $REST_BAN; do out="$out $s:$m:base"; done; done
    fi
    if [ "$p" = deepseek ] || [ "$p" = all ]; then
      out="$out py:deepseek-pt:base py:deepseek-cp:base"
      for m in deepseek deepseek-pt deepseek-cp; do for s in $REST_BAN; do out="$out $s:$m:base"; done; done
    fi
    if [ "$p" = interp ] || [ "$p" = all ]; then out="$out $REST_INTERP"; fi
  done
  echo $out
}

# Pairs for analysis/regime_bans.py once the runs exist (missing runs are skipped by the caller).
REST_PAIRS="qwen/base:qwen-pt/base qwen/base:qwen-cp/base qwen-cp/base:qwen-pt/base \
deepseek/base:deepseek-pt/base deepseek/base:deepseek-cp/base deepseek-cp/base:deepseek-pt/base"
