# Ban benchmark: deepseek-cp/base minus deepseek/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | deepseek/base | 263 | 0.0708 | 0.2624 | 0.1041 | 0.1138 | 0.622 |
| sban | deepseek-cp/base | 263 | 0.0721 | 0.2347 | 0.0988 | 0.1066 | 0.677 |
| sban-syn | deepseek/base | 249 | 0.0558 | 0.4499 | 0.1136 | 0.1173 | 0.476 |
| sban-syn | deepseek-cp/base | 249 | 0.0530 | 0.4524 | 0.1051 | 0.1103 | 0.481 |
| ctl-self | deepseek/base | 357 | 0.1191 | 0.0169 | 0.1194 | 0.1238 | 0.962 |
| ctl-self | deepseek-cp/base | 357 | 0.1110 | 0.0175 | 0.1115 | 0.1159 | 0.958 |
| ctl-neutral | deepseek/base | 358 | 0.1242 | 0.0000 | 0.1242 | 0.1235 | 1.006 |
| ctl-neutral | deepseek-cp/base | 358 | 0.1156 | 0.0000 | 0.1156 | 0.1156 | 1.000 |
| ctl-prefix | deepseek/base | 263 | 0.1047 | 0.1976 | 0.1261 | 0.1138 | 0.920 |
| ctl-prefix | deepseek-cp/base | 263 | 0.1008 | 0.1972 | 0.1215 | 0.1066 | 0.945 |

## deepseek-cp/base minus deepseek/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | +0.0013 [-0.0050, +0.0078] n=263 |
| sban | cost_vs_self | -0.0112 [-0.0189, -0.0041] n=262 * |
| sban | cost_vs_neutral | -0.0112 [-0.0192, -0.0035] n=263 * |
| sban | unconstrained_pass | -0.0072 [-0.0129, -0.0015] n=263 * |
| sban-syn | success | -0.0028 [-0.0075, +0.0019] n=249 |
| sban-syn | cost_vs_self | -0.0047 [-0.0119, +0.0025] n=248 |
| sban-syn | cost_vs_neutral | -0.0059 [-0.0132, +0.0013] n=249 |
| sban-syn | unconstrained_pass | -0.0070 [-0.0133, -0.0008] n=249 * |
| ctl-self | success | -0.0081 [-0.0146, -0.0020] n=357 * |
| ctl-self | unconstrained_pass | -0.0079 [-0.0132, -0.0026] n=357 * |
| ctl-neutral | success | -0.0086 [-0.0146, -0.0029] n=358 * |
| ctl-neutral | unconstrained_pass | -0.0078 [-0.0132, -0.0026] n=358 * |
| ctl-prefix | success | -0.0039 [-0.0102, +0.0021] n=263 |
| ctl-prefix | unconstrained_pass | -0.0072 [-0.0129, -0.0015] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.0101 [-0.0150, -0.0054] n=500 * |
| greedy_pass | -0.0300 [-0.0600, +0.0000] n=500 |
| distinct_approach | +0.5027 [+0.3126, +0.6892] n=156 * |
| mass_coverage | +0.0156 [+0.0040, +0.0277] n=156 * |
| rare_recall | +0.0066 [+0.0020, +0.0112] n=156 * |
| kl_human_model | -0.0040 [-0.0276, +0.0185] n=156 |
| distinct_ast | +1.4473 [+1.1431, +1.7577] n=156 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
