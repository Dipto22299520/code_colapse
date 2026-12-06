# Ban benchmark: qwen.hwide/step-000528 minus qwen/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | qwen/base | 263 | 0.0747 | 0.2470 | 0.1135 | 0.1241 | 0.602 |
| sban | qwen.hwide/step-000528 | 263 | 0.0706 | 0.2935 | 0.1123 | 0.1152 | 0.613 |
| sban-syn | qwen/base | 249 | 0.0621 | 0.3761 | 0.1048 | 0.1199 | 0.518 |
| sban-syn | qwen.hwide/step-000528 | 249 | 0.0539 | 0.4706 | 0.1014 | 0.1093 | 0.493 |
| ctl-self | qwen/base | 357 | 0.1234 | 0.0162 | 0.1237 | 0.1314 | 0.939 |
| ctl-self | qwen.hwide/step-000528 | 357 | 0.1157 | 0.0139 | 0.1159 | 0.1195 | 0.968 |
| ctl-neutral | qwen/base | 358 | 0.1267 | 0.0000 | 0.1267 | 0.1310 | 0.967 |
| ctl-neutral | qwen.hwide/step-000528 | 358 | 0.1199 | 0.0000 | 0.1199 | 0.1192 | 1.006 |
| ctl-prefix | qwen/base | 263 | 0.1125 | 0.1633 | 0.1384 | 0.1241 | 0.906 |
| ctl-prefix | qwen.hwide/step-000528 | 263 | 0.1229 | 0.2107 | 0.1494 | 0.1152 | 1.067 |

## qwen.hwide/step-000528 minus qwen/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0041 [-0.0153, +0.0067] n=263 |
| sban | cost_vs_self | +0.0007 [-0.0099, +0.0114] n=262 |
| sban | cost_vs_neutral | -0.0007 [-0.0118, +0.0104] n=263 |
| sban | unconstrained_pass | -0.0089 [-0.0184, +0.0004] n=263 |
| sban-syn | success | -0.0082 [-0.0176, +0.0007] n=249 |
| sban-syn | cost_vs_self | -0.0001 [-0.0113, +0.0113] n=248 |
| sban-syn | cost_vs_neutral | +0.0028 [-0.0089, +0.0139] n=249 |
| sban-syn | unconstrained_pass | -0.0105 [-0.0217, +0.0003] n=249 |
| ctl-self | success | -0.0077 [-0.0175, +0.0018] n=357 |
| ctl-self | unconstrained_pass | -0.0119 [-0.0211, -0.0028] n=357 * |
| ctl-neutral | success | -0.0068 [-0.0169, +0.0031] n=358 |
| ctl-neutral | unconstrained_pass | -0.0118 [-0.0212, -0.0027] n=358 * |
| ctl-prefix | success | +0.0105 [-0.0023, +0.0236] n=263 |
| ctl-prefix | unconstrained_pass | -0.0089 [-0.0184, +0.0004] n=263 |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.0127 [-0.0227, -0.0027] n=500 * |
| greedy_pass | -0.0360 [-0.0700, -0.0020] n=500 * |
| distinct_approach | +1.4750 [+1.1102, +1.8461] n=164 * |
| mass_coverage | +0.0607 [+0.0388, +0.0832] n=164 * |
| rare_recall | +0.0367 [+0.0268, +0.0477] n=164 * |
| kl_human_model | -0.0282 [-0.0838, +0.0257] n=164 |
| distinct_ast | +0.2740 [-0.1457, +0.7099] n=164 |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
