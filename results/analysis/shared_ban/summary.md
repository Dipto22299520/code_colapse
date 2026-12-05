# Shared bans and filtered pass@k (no new sampling)

Runs: qwen/base, qwen/step-001119 (reference: qwen/base). Samples per task: 256 unconstrained (T = 1.0).
Ban rule: feature in BANS, used by >= 30% and avoided by >= 20% of human solutions; most-used candidate per tier.
Filtered pass@k = pass@k counting only correct programs that do not use the banned feature.
Retention = share of a task's correct programs that avoid the feature (tasks solved by every run).

Tier judgment calls: c:dict -> approach, c:set -> approach, b:enumerate -> approach, b:zip -> approach, c:slice_step -> syntax, c:nested_loop -> syntax.

## Tier: approach

Tasks with a approach ban: 263 of 500 (237 have no eligible feature). Solved unconstrained by every run: 134.

| metric | qwen/base | qwen/step-001119 | qwen/step-001119 − qwen/base (95% CI) |
|---|---|---|---|
| sampled_pass@1 | 0.1241 | 0.1077 | -0.0164 [-0.0269, -0.0063] |
| greedy_pass@1 | 0.2091 | 0.1635 | -0.0456 [-0.0913, +0.0000] |
| filtered_pass@1 | 0.0667 | 0.0618 | -0.0049 [-0.0158, +0.0056] |
| filtered_pass@10 | 0.2456 | 0.2316 | -0.0140 [-0.0405, +0.0121] |
| filtered_pass@100 | 0.4597 | 0.4273 | -0.0325 [-0.0707, +0.0051] |
| route_exists | 0.5551 | 0.5057 | -0.0494 [-0.0989, +0.0000] |
| retention_share | 0.5896 | 0.6179 | +0.0283 [-0.0318, +0.0892] |

Ban mix: c:maxmin 72, c:dict 29, c:sort 25, b:sum 24, a:join 15, m:math 15, m:collections 15, a:count 14, b:abs 12, c:set 12, b:pow 9, a:find 6, c:recursion 5, a:index 3, m:bisect 2, m:decimal 1, m:numpy 1, m:heapq 1, a:replace 1, m:itertools 1

| banned feature | tasks | qwen/base filtered@1 | qwen/base retention | qwen/step-001119 filtered@1 | qwen/step-001119 retention |
|---|---|---|---|---|---|
| c:maxmin | 72 | 0.0415 | 0.523 | 0.0307 | 0.514 |
| c:dict | 29 | 0.0501 | 0.792 | 0.0314 | 0.502 |
| c:sort | 25 | 0.0672 | 0.726 | 0.0586 | 0.697 |
| b:sum | 24 | 0.0519 | 0.477 | 0.0679 | 0.568 |
| a:join | 15 | 0.1260 | 0.512 | 0.1299 | 0.631 |
| m:math | 15 | 0.1091 | 0.433 | 0.1005 | 0.626 |
| m:collections | 15 | 0.0333 | 0.684 | 0.0422 | 0.716 |
| a:count | 14 | 0.2589 | 0.717 | 0.2754 | 0.737 |
| b:abs | 12 | 0.0023 | 0.170 | 0.0173 | 0.544 |
| c:set | 12 | 0.0736 | 0.462 | 0.0762 | 0.649 |
| b:pow | 9 | 0.0417 | 0.798 | 0.0109 | 0.174 |
| a:find | 6 | 0.0020 | 1.000 | 0.0013 | 1.000 |
| c:recursion | 5 | 0.0023 | 1.000 | 0.0023 | 1.000 |
| a:index | 3 | 0.1432 | 0.396 | 0.2031 | 0.945 |
| m:bisect | 2 | 0.0137 | 1.000 | 0.0254 | 1.000 |
| m:decimal | 1 | 0.5859 | 0.993 | 0.1953 | 0.926 |
| m:numpy | 1 | 0.1367 | nan | 0.0000 | nan |
| m:heapq | 1 | 0.0039 | nan | 0.0000 | nan |
| a:replace | 1 | 0.0352 | 0.750 | 0.0117 | 0.750 |
| m:itertools | 1 | 0.0000 | nan | 0.0000 | nan |

## Tier: syntax

Tasks with a syntax ban: 249 of 500 (251 have no eligible feature). Solved unconstrained by every run: 127.

| metric | qwen/base | qwen/step-001119 | qwen/step-001119 − qwen/base (95% CI) |
|---|---|---|---|
| sampled_pass@1 | 0.1199 | 0.1036 | -0.0163 [-0.0271, -0.0059] |
| greedy_pass@1 | 0.1928 | 0.1446 | -0.0482 [-0.0964, +0.0000] |
| filtered_pass@1 | 0.0626 | 0.0486 | -0.0140 [-0.0232, -0.0055] |
| filtered_pass@10 | 0.2187 | 0.1873 | -0.0314 [-0.0557, -0.0081] |
| filtered_pass@100 | 0.4318 | 0.3991 | -0.0327 [-0.0678, +0.0031] |
| route_exists | 0.5261 | 0.4859 | -0.0402 [-0.0884, +0.0080] |
| retention_share | 0.5486 | 0.4536 | -0.0950 [-0.1505, -0.0417] |

Ban mix: c:comprehension 97, c:for 68, c:nested_loop 41, c:while 25, c:slice_step 13, c:lambda 5

| banned feature | tasks | qwen/base filtered@1 | qwen/base retention | qwen/step-001119 filtered@1 | qwen/step-001119 retention |
|---|---|---|---|---|---|
| c:comprehension | 97 | 0.0263 | 0.553 | 0.0190 | 0.437 |
| c:for | 68 | 0.1306 | 0.575 | 0.0964 | 0.419 |
| c:nested_loop | 41 | 0.0391 | 0.517 | 0.0340 | 0.385 |
| c:while | 25 | 0.0692 | 0.558 | 0.0687 | 0.610 |
| c:slice_step | 13 | 0.0529 | 0.365 | 0.0436 | 0.512 |
| c:lambda | 5 | 0.0281 | 0.750 | 0.0055 | 0.738 |

_Generated 2026-11-15 11:09 in 27 s._
