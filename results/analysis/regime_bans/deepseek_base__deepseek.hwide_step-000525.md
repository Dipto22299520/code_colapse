# Ban benchmark: deepseek.hwide/step-000525 minus deepseek/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | deepseek/base | 263 | 0.0708 | 0.2624 | 0.1041 | 0.0340 | 2.084 |
| sban | deepseek.hwide/step-000525 | 263 | 0.0487 | 0.2663 | 0.0793 | 0.0811 | 0.601 |
| sban-syn | deepseek/base | 249 | 0.0558 | 0.4499 | 0.1136 | 0.0328 | 1.700 |
| sban-syn | deepseek.hwide/step-000525 | 249 | 0.0397 | 0.4666 | 0.0797 | 0.0860 | 0.461 |
| ctl-self | deepseek/base | 357 | 0.1191 | 0.0169 | 0.1194 | 0.0381 | 3.127 |
| ctl-self | deepseek.hwide/step-000525 | 357 | 0.0865 | 0.0174 | 0.0867 | 0.0878 | 0.985 |
| ctl-neutral | deepseek/base | 358 | 0.1242 | 0.0000 | 0.1242 | 0.0380 | 3.268 |
| ctl-neutral | deepseek.hwide/step-000525 | 358 | 0.0868 | 0.0000 | 0.0868 | 0.0876 | 0.990 |
| ctl-prefix | deepseek/base | 263 | 0.1047 | 0.1976 | 0.1261 | 0.0340 | 3.080 |
| ctl-prefix | deepseek.hwide/step-000525 | 263 | 0.0935 | 0.1792 | 0.1084 | 0.0811 | 1.153 |

## deepseek.hwide/step-000525 minus deepseek/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0221 [-0.0339, -0.0112] n=263 * |
| sban | cost_vs_self | -0.0075 [-0.0175, +0.0021] n=262 |
| sban | cost_vs_neutral | -0.0126 [-0.0231, -0.0023] n=263 * |
| sban | unconstrained_pass | +0.0471 [+0.0308, +0.0645] n=263 * |
| sban-syn | success | -0.0161 [-0.0276, -0.0058] n=249 * |
| sban-syn | cost_vs_self | -0.0132 [-0.0253, -0.0020] n=248 * |
| sban-syn | cost_vs_neutral | -0.0188 [-0.0315, -0.0073] n=249 * |
| sban-syn | unconstrained_pass | +0.0532 [+0.0359, +0.0719] n=249 * |
| ctl-self | success | -0.0327 [-0.0458, -0.0204] n=357 * |
| ctl-self | unconstrained_pass | +0.0497 [+0.0352, +0.0649] n=357 * |
| ctl-neutral | success | -0.0374 [-0.0504, -0.0252] n=358 * |
| ctl-neutral | unconstrained_pass | +0.0496 [+0.0350, +0.0651] n=358 * |
| ctl-prefix | success | -0.0112 [-0.0260, +0.0027] n=263 |
| ctl-prefix | unconstrained_pass | +0.0471 [+0.0308, +0.0645] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | +0.0722 [+0.0576, +0.0877] n=500 * |
| greedy_pass | +0.0740 [+0.0400, +0.1080] n=500 * |
| distinct_approach | +0.8674 [+0.2619, +1.4759] n=73 * |
| mass_coverage | +0.1037 [+0.0654, +0.1443] n=73 * |
| rare_recall | +0.0190 [+0.0016, +0.0365] n=73 * |
| kl_human_model | -0.1726 [-0.2684, -0.0825] n=73 * |
| distinct_ast | -1.1603 [-1.9455, -0.3608] n=73 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
