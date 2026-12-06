# Ban benchmark: qwen.hnarrow/step-000528 minus qwen.hwide/step-000528

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | qwen.hwide/step-000528 | 263 | 0.0706 | 0.2935 | 0.1123 | 0.1152 | 0.613 |
| sban | qwen.hnarrow/step-000528 | 263 | 0.0712 | 0.3162 | 0.1233 | 0.1235 | 0.577 |
| sban-syn | qwen.hwide/step-000528 | 249 | 0.0539 | 0.4706 | 0.1014 | 0.1093 | 0.493 |
| sban-syn | qwen.hnarrow/step-000528 | 249 | 0.0594 | 0.4815 | 0.1178 | 0.1183 | 0.502 |
| ctl-self | qwen.hwide/step-000528 | 357 | 0.1157 | 0.0139 | 0.1159 | 0.1195 | 0.968 |
| ctl-self | qwen.hnarrow/step-000528 | 357 | 0.1284 | 0.0119 | 0.1287 | 0.1310 | 0.980 |
| ctl-neutral | qwen.hwide/step-000528 | 358 | 0.1199 | 0.0000 | 0.1199 | 0.1192 | 1.006 |
| ctl-neutral | qwen.hnarrow/step-000528 | 358 | 0.1311 | 0.0000 | 0.1311 | 0.1306 | 1.003 |
| ctl-prefix | qwen.hwide/step-000528 | 263 | 0.1229 | 0.2107 | 0.1494 | 0.1152 | 1.067 |
| ctl-prefix | qwen.hnarrow/step-000528 | 263 | 0.1269 | 0.2139 | 0.1540 | 0.1235 | 1.028 |

## qwen.hnarrow/step-000528 minus qwen.hwide/step-000528

| suite | statistic | B − A |
|---|---|---|
| sban | success | +0.0007 [-0.0093, +0.0108] n=263 |
| sban | cost_vs_self | +0.0097 [-0.0010, +0.0205] n=262 |
| sban | cost_vs_neutral | +0.0072 [-0.0019, +0.0165] n=263 |
| sban | unconstrained_pass | +0.0083 [-0.0011, +0.0176] n=263 |
| sban-syn | success | +0.0055 [-0.0039, +0.0150] n=249 |
| sban-syn | cost_vs_self | +0.0035 [-0.0063, +0.0131] n=248 |
| sban-syn | cost_vs_neutral | +0.0031 [-0.0078, +0.0138] n=249 |
| sban-syn | unconstrained_pass | +0.0089 [-0.0014, +0.0189] n=249 |
| ctl-self | success | +0.0127 [+0.0041, +0.0215] n=357 * |
| ctl-self | unconstrained_pass | +0.0115 [+0.0029, +0.0205] n=357 * |
| ctl-neutral | success | +0.0112 [+0.0021, +0.0203] n=358 * |
| ctl-neutral | unconstrained_pass | +0.0114 [+0.0027, +0.0202] n=358 * |
| ctl-prefix | success | +0.0040 [-0.0090, +0.0178] n=263 |
| ctl-prefix | unconstrained_pass | +0.0083 [-0.0011, +0.0176] n=263 |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | +0.0161 [+0.0072, +0.0252] n=500 * |
| greedy_pass | -0.0140 [-0.0460, +0.0180] n=500 |
| distinct_approach | -2.5841 [-2.8559, -2.3116] n=172 * |
| mass_coverage | -0.0436 [-0.0627, -0.0240] n=172 * |
| rare_recall | -0.0531 [-0.0618, -0.0451] n=172 * |
| kl_human_model | -0.1102 [-0.1551, -0.0644] n=172 * |
| distinct_ast | -1.3837 [-1.7404, -1.0299] n=172 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
