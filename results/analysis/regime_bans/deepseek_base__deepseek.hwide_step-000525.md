# Ban benchmark: deepseek.hwide/step-000525 minus deepseek/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | deepseek/base | 263 | 0.0708 | 0.2624 | 0.1041 | 0.1138 | 0.622 |
| sban | deepseek.hwide/step-000525 | 263 | 0.0487 | 0.2663 | 0.0793 | 0.0811 | 0.601 |
| sban-syn | deepseek/base | 249 | 0.0558 | 0.4499 | 0.1136 | 0.1173 | 0.476 |
| sban-syn | deepseek.hwide/step-000525 | 249 | 0.0397 | 0.4666 | 0.0797 | 0.0860 | 0.461 |
| ctl-self | deepseek/base | 357 | 0.1191 | 0.0169 | 0.1194 | 0.1238 | 0.962 |
| ctl-self | deepseek.hwide/step-000525 | 357 | 0.0865 | 0.0174 | 0.0867 | 0.0878 | 0.985 |
| ctl-neutral | deepseek/base | 358 | 0.1242 | 0.0000 | 0.1242 | 0.1235 | 1.006 |
| ctl-neutral | deepseek.hwide/step-000525 | 358 | 0.0868 | 0.0000 | 0.0868 | 0.0876 | 0.990 |
| ctl-prefix | deepseek/base | 263 | 0.1047 | 0.1976 | 0.1261 | 0.1138 | 0.920 |
| ctl-prefix | deepseek.hwide/step-000525 | 263 | 0.0935 | 0.1792 | 0.1084 | 0.0811 | 1.153 |

## deepseek.hwide/step-000525 minus deepseek/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0221 [-0.0339, -0.0112] n=263 * |
| sban | cost_vs_self | -0.0075 [-0.0175, +0.0021] n=262 |
| sban | cost_vs_neutral | -0.0126 [-0.0231, -0.0023] n=263 * |
| sban | unconstrained_pass | -0.0327 [-0.0467, -0.0196] n=263 * |
| sban-syn | success | -0.0161 [-0.0276, -0.0058] n=249 * |
| sban-syn | cost_vs_self | -0.0132 [-0.0253, -0.0020] n=248 * |
| sban-syn | cost_vs_neutral | -0.0188 [-0.0315, -0.0073] n=249 * |
| sban-syn | unconstrained_pass | -0.0313 [-0.0453, -0.0185] n=249 * |
| ctl-self | success | -0.0327 [-0.0458, -0.0204] n=357 * |
| ctl-self | unconstrained_pass | -0.0360 [-0.0490, -0.0237] n=357 * |
| ctl-neutral | success | -0.0374 [-0.0504, -0.0252] n=358 * |
| ctl-neutral | unconstrained_pass | -0.0359 [-0.0484, -0.0241] n=358 * |
| ctl-prefix | success | -0.0112 [-0.0260, +0.0027] n=263 |
| ctl-prefix | unconstrained_pass | -0.0327 [-0.0467, -0.0196] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.0414 [-0.0526, -0.0304] n=500 * |
| greedy_pass | -0.0540 [-0.0860, -0.0240] n=500 * |
| distinct_approach | +2.0490 [+1.7172, +2.3776] n=142 * |
| mass_coverage | +0.0806 [+0.0597, +0.1023] n=142 * |
| rare_recall | +0.0479 [+0.0375, +0.0592] n=142 * |
| kl_human_model | -0.0407 [-0.0984, +0.0167] n=142 |
| distinct_ast | +1.2966 [+0.7211, +1.8623] n=142 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
