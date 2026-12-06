# Ban benchmark: qwen/step-001119 minus qwen/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | qwen/base | 263 | 0.0747 | 0.2470 | 0.1135 | 0.1241 | 0.602 |
| sban | qwen/step-001119 | 263 | 0.0658 | 0.2788 | 0.1024 | 0.1077 | 0.611 |
| sban-syn | qwen/base | 249 | 0.0621 | 0.3761 | 0.1048 | 0.1199 | 0.518 |
| sban-syn | qwen/step-001119 | 249 | 0.0549 | 0.4689 | 0.0968 | 0.1036 | 0.530 |
| ctl-self | qwen/base | 357 | 0.1234 | 0.0162 | 0.1237 | 0.1314 | 0.939 |
| ctl-self | qwen/step-001119 | 357 | 0.1090 | 0.0175 | 0.1094 | 0.1128 | 0.966 |
| ctl-neutral | qwen/base | 358 | 0.1267 | 0.0000 | 0.1267 | 0.1310 | 0.967 |
| ctl-neutral | qwen/step-001119 | 358 | 0.1102 | 0.0000 | 0.1102 | 0.1126 | 0.979 |
| ctl-prefix | qwen/base | 263 | 0.1125 | 0.1633 | 0.1384 | 0.1241 | 0.906 |
| ctl-prefix | qwen/step-001119 | 263 | 0.1209 | 0.1989 | 0.1444 | 0.1077 | 1.123 |

## qwen/step-001119 minus qwen/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0089 [-0.0202, +0.0021] n=263 |
| sban | cost_vs_self | -0.0003 [-0.0112, +0.0107] n=262 |
| sban | cost_vs_neutral | -0.0053 [-0.0169, +0.0062] n=263 |
| sban | unconstrained_pass | -0.0164 [-0.0269, -0.0063] n=263 * |
| sban-syn | success | -0.0072 [-0.0168, +0.0020] n=249 |
| sban-syn | cost_vs_self | -0.0101 [-0.0218, +0.0014] n=248 |
| sban-syn | cost_vs_neutral | -0.0070 [-0.0183, +0.0041] n=249 |
| sban-syn | unconstrained_pass | -0.0163 [-0.0271, -0.0059] n=249 * |
| ctl-self | success | -0.0144 [-0.0246, -0.0044] n=357 * |
| ctl-self | unconstrained_pass | -0.0186 [-0.0282, -0.0092] n=357 * |
| ctl-neutral | success | -0.0165 [-0.0278, -0.0055] n=358 * |
| ctl-neutral | unconstrained_pass | -0.0185 [-0.0281, -0.0090] n=358 * |
| ctl-prefix | success | +0.0084 [-0.0031, +0.0202] n=263 |
| ctl-prefix | unconstrained_pass | -0.0164 [-0.0269, -0.0063] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.0127 [-0.0226, -0.0024] n=500 * |
| greedy_pass | -0.0300 [-0.0640, +0.0040] n=500 |
| distinct_approach | +1.3116 [+0.8807, +1.7462] n=164 * |
| mass_coverage | +0.0662 [+0.0452, +0.0884] n=164 * |
| rare_recall | +0.0544 [+0.0438, +0.0653] n=164 * |
| kl_human_model | -0.1162 [-0.1707, -0.0655] n=164 * |
| distinct_ast | +0.2539 [-0.1518, +0.6652] n=164 |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
