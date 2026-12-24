# The plan v2 GPU jobs left after kill checks 1 and 2, as <suite>:<model>:<ckpt>.
# Sourced by scripts/colab/run.sh. Already finished and not listed: the ban benchmark on qwen-pt
# (RTX 5070 Ti) and on deepseek base (DGX Spark).
#   rest_jobs [part ...]   part = qwen | deepseek | interp | all (default all)
#     qwen      ban benchmark (sban, ctl-self, ctl-neutral, ctl-prefix, sban-syn) on qwen-cp
#     deepseek  py eval (n=256, scored) of deepseek-pt, deepseek-cp; ban benchmark on both
#     interp    py eval of H-narrow -> H-wide interpolations (alpha 0.25, 0.50, 0.75); needs the
#               qwen.hwide and qwen.hnarrow step-000528 checkpoints
# Parts can be split across machines: each job writes only its own runs/<suite>/<model>/<ckpt>.
REST_BAN="sban ctl-self ctl-neutral ctl-prefix sban-syn"
# 24 Dec, ban-following runs (not part of "all"; each part is ordered so that a stopped queue is
# still useful):
#     wording   the three other ban wordings on the two released 1.5B models (6 jobs, small)
#     ladder    no-ban baseline + approach bans + syntax bans + self-evident control on larger
#               released models: Qwen2.5-Coder 7B, 3B, 0.5B and DeepSeek-Coder 6.7B (16 jobs)
#     ladder2   the three other wordings on the 7B models (6 jobs)
#     extra     baseline + approach bans on Phi-4-mini, Qwen3-4B and Qwen2.5-Coder-14B (4-bit) (6 jobs)
NEW_WORDINGS="sban-end sban-strong sban-sys"
NEW_LADDER="qwen7b deepseek7b qwen3b qwen05"
NEW_EXTRA="phi4mini qwen3n4b qwen14b"
# The ban-following fix: Qwen 1.5B tuned on tasks/sft_ban{pair,triv,plain}.jsonl (run.sh train).
#     fix1   the paired-ban model on approach bans and without a ban (2 jobs): does it work at all?
#     fix2   the two control models on the same, then syntax bans and an unseen wording on all three (10 jobs)
FIX_CKPT=step-000462   # 2450 examples, batches of 16, 3 epochs
# Attention boost on the released Qwen 1.5B (src/collapse/boost.py), no training. boost-1 changes
# nothing and is the baseline of that sampler. ctl-self: the same boost on an irrelevant ban, to
# see what the boost costs when there is nothing to obey.
#     boost   6 jobs, the most useful first
REST_INTERP="py:qwen.hwide:interp-0.25 py:qwen.hwide:interp-0.50 py:qwen.hwide:interp-0.75"

rest_jobs() {
  local p m s out=""
  for p in ${@:-all}; do
    case "$p" in qwen|deepseek|interp|all|wording|ladder|ladder2|extra|l4a|l4b|l4c|fix1|fix2|boost) ;;
      *) echo "unknown part: $p (qwen, deepseek, interp, all, wording, ladder, ladder2, extra, l4a, l4b, l4c, fix1, fix2, boost)" >&2; return 1 ;; esac
    # The same 28 jobs as ladder + ladder2 + extra, split over three L4 runtimes so that no run is
    # shared (use these three OR the three parts above, never both). Most useful jobs first.
    if [ "$p" = l4a ]; then
      for s in free sban $NEW_WORDINGS sban-syn ctl-self; do out="$out $s:qwen7b:base"; done
      out="$out free:qwen14b:base sban:qwen14b:base"
    fi
    if [ "$p" = boost ]; then
      out="$out sban:qwen:boost-1 sban:qwen:boost-16 sban:qwen:boost-4 ctl-self:qwen:boost-16 ctl-self:qwen:boost-1 sban:qwen:boost-64"
    fi
    if [ "$p" = fix1 ]; then for s in sban free; do out="$out $s:qwen.banpair:$FIX_CKPT"; done; fi
    if [ "$p" = fix2 ]; then
      for s in sban free; do for m in qwen.bantriv qwen.banplain; do out="$out $s:$m:$FIX_CKPT"; done; done
      for s in sban-syn sban-end; do for m in qwen.banpair qwen.bantriv qwen.banplain; do out="$out $s:$m:$FIX_CKPT"; done; done
    fi
    if [ "$p" = l4b ]; then for s in free sban sban-syn ctl-self; do out="$out $s:deepseek7b:base"; done; fi
    if [ "$p" = l4c ]; then
      for m in qwen3b qwen05 phi4mini qwen3n4b; do for s in free sban; do out="$out $s:$m:base"; done; done
      for m in qwen3b qwen05; do for s in sban-syn ctl-self; do out="$out $s:$m:base"; done; done
      for s in $NEW_WORDINGS; do out="$out $s:deepseek7b:base"; done
    fi
    if [ "$p" = wording ]; then for m in qwen deepseek; do for s in $NEW_WORDINGS; do out="$out $s:$m:base"; done; done; fi
    if [ "$p" = ladder ]; then
      for m in $NEW_LADDER; do for s in free sban; do out="$out $s:$m:base"; done; done
      for m in $NEW_LADDER; do for s in sban-syn ctl-self; do out="$out $s:$m:base"; done; done
    fi
    if [ "$p" = ladder2 ]; then for m in qwen7b deepseek7b; do for s in $NEW_WORDINGS; do out="$out $s:$m:base"; done; done; fi
    if [ "$p" = extra ]; then for m in $NEW_EXTRA; do for s in free sban; do out="$out $s:$m:base"; done; done; fi
    if [ "$p" = qwen ] || [ "$p" = all ]; then
      for s in $REST_BAN; do out="$out $s:qwen-cp:base"; done
    fi
    if [ "$p" = deepseek ] || [ "$p" = all ]; then
      out="$out py:deepseek-pt:base py:deepseek-cp:base"
      for m in deepseek-pt deepseek-cp; do for s in $REST_BAN; do out="$out $s:$m:base"; done; done
    fi
    if [ "$p" = interp ] || [ "$p" = all ]; then out="$out $REST_INTERP"; fi
  done
  echo $out
}

# Pairs for analysis/regime_bans.py once the runs exist (missing runs are skipped by the caller).
REST_PAIRS="qwen/base:qwen-pt/base qwen/base:qwen-cp/base qwen-cp/base:qwen-pt/base \
deepseek/base:deepseek-pt/base deepseek/base:deepseek-cp/base deepseek-cp/base:deepseek-pt/base"
