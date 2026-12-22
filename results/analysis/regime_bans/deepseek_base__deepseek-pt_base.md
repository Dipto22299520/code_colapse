# Ban benchmark: deepseek-pt/base minus deepseek/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | deepseek/base | 263 | 0.0708 | 0.2624 | 0.1041 | 0.1138 | 0.622 |
| sban | deepseek-pt/base | 263 | 0.0203 | 0.1903 | 0.0276 | 0.0302 | 0.672 |
| sban-syn | deepseek/base | 249 | 0.0558 | 0.4499 | 0.1136 | 0.1173 | 0.476 |
| sban-syn | deepseek-pt/base | 249 | 0.0118 | 0.3914 | 0.0275 | 0.0332 | 0.355 |
| ctl-self | deepseek/base | 357 | 0.1191 | 0.0169 | 0.1194 | 0.1238 | 0.962 |
| ctl-self | deepseek-pt/base | 357 | 0.0312 | 0.0390 | 0.0315 | 0.0348 | 0.896 |
| ctl-neutral | deepseek/base | 358 | 0.1242 | 0.0000 | 0.1242 | 0.1235 | 1.006 |
| ctl-neutral | deepseek-pt/base | 358 | 0.0365 | 0.0000 | 0.0365 | 0.0347 | 1.052 |
| ctl-prefix | deepseek/base | 263 | 0.1047 | 0.1976 | 0.1261 | 0.1138 | 0.920 |
| ctl-prefix | deepseek-pt/base | 263 | 0.0725 | 0.1483 | 0.0818 | 0.0302 | 2.406 |

## deepseek-pt/base minus deepseek/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0506 [-0.0661, -0.0366] n=263 * |
| sban | cost_vs_self | -0.0321 [-0.0445, -0.0210] n=262 * |
| sban | cost_vs_neutral | -0.0337 [-0.0469, -0.0222] n=263 * |
| sban | unconstrained_pass | -0.0836 [-0.1047, -0.0643] n=263 * |
| sban-syn | success | -0.0440 [-0.0598, -0.0298] n=249 * |
| sban-syn | cost_vs_self | -0.0406 [-0.0560, -0.0263] n=248 * |
| sban-syn | cost_vs_neutral | -0.0384 [-0.0533, -0.0250] n=249 * |
| sban-syn | unconstrained_pass | -0.0841 [-0.1059, -0.0641] n=249 * |
| ctl-self | success | -0.0879 [-0.1063, -0.0702] n=357 * |
| ctl-self | unconstrained_pass | -0.0890 [-0.1073, -0.0712] n=357 * |
| ctl-neutral | success | -0.0876 [-0.1055, -0.0708] n=358 * |
| ctl-neutral | unconstrained_pass | -0.0887 [-0.1071, -0.0712] n=358 * |
| ctl-prefix | success | -0.0321 [-0.0476, -0.0178] n=263 * |
| ctl-prefix | unconstrained_pass | -0.0836 [-0.1047, -0.0643] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.1140 [-0.1312, -0.0976] n=500 * |
| greedy_pass | -0.0840 [-0.1180, -0.0520] n=500 * |
| distinct_approach | +2.7882 [+2.3583, +3.2027] n=97 * |
| mass_coverage | +0.0667 [+0.0410, +0.0917] n=97 * |
| rare_recall | +0.0586 [+0.0475, +0.0701] n=97 * |
| kl_human_model | -0.0215 [-0.0776, +0.0323] n=97 |
| distinct_ast | +4.7984 [+4.0725, +5.5241] n=97 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
