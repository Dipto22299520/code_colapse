# Ban benchmark: qwen.hnarrow/step-000528 minus qwen/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | qwen/base | 263 | 0.0747 | 0.2470 | 0.1135 | 0.1241 | 0.602 |
| sban | qwen.hnarrow/step-000528 | 263 | 0.0712 | 0.3162 | 0.1233 | 0.1235 | 0.577 |
| sban-syn | qwen/base | 249 | 0.0621 | 0.3761 | 0.1048 | 0.1199 | 0.518 |
| sban-syn | qwen.hnarrow/step-000528 | 249 | 0.0594 | 0.4815 | 0.1178 | 0.1183 | 0.502 |
| ctl-self | qwen/base | 357 | 0.1234 | 0.0162 | 0.1237 | 0.1314 | 0.939 |
| ctl-self | qwen.hnarrow/step-000528 | 357 | 0.1284 | 0.0119 | 0.1287 | 0.1310 | 0.980 |
| ctl-neutral | qwen/base | 358 | 0.1267 | 0.0000 | 0.1267 | 0.1310 | 0.967 |
| ctl-neutral | qwen.hnarrow/step-000528 | 358 | 0.1311 | 0.0000 | 0.1311 | 0.1306 | 1.003 |
| ctl-prefix | qwen/base | 263 | 0.1125 | 0.1633 | 0.1384 | 0.1241 | 0.906 |
| ctl-prefix | qwen.hnarrow/step-000528 | 263 | 0.1269 | 0.2139 | 0.1540 | 0.1235 | 1.028 |

## qwen.hnarrow/step-000528 minus qwen/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0034 [-0.0157, +0.0086] n=263 |
| sban | cost_vs_self | +0.0103 [-0.0026, +0.0236] n=262 |
| sban | cost_vs_neutral | +0.0065 [-0.0058, +0.0194] n=263 |
| sban | unconstrained_pass | -0.0006 [-0.0133, +0.0114] n=263 |
| sban-syn | success | -0.0027 [-0.0138, +0.0080] n=249 |
| sban-syn | cost_vs_self | +0.0035 [-0.0092, +0.0161] n=248 |
| sban-syn | cost_vs_neutral | +0.0060 [-0.0074, +0.0191] n=249 |
| sban-syn | unconstrained_pass | -0.0016 [-0.0144, +0.0111] n=249 |
| ctl-self | success | +0.0050 [-0.0063, +0.0162] n=357 |
| ctl-self | unconstrained_pass | -0.0004 [-0.0116, +0.0108] n=357 |
| ctl-neutral | success | +0.0044 [-0.0075, +0.0162] n=358 |
| ctl-neutral | unconstrained_pass | -0.0004 [-0.0118, +0.0107] n=358 |
| ctl-prefix | success | +0.0144 [+0.0029, +0.0265] n=263 * |
| ctl-prefix | unconstrained_pass | -0.0006 [-0.0133, +0.0114] n=263 |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | +0.0035 [-0.0077, +0.0146] n=500 |
| greedy_pass | -0.0500 [-0.0840, -0.0160] n=500 * |
| distinct_approach | -1.0519 [-1.4390, -0.6717] n=166 * |
| mass_coverage | +0.0171 [-0.0047, +0.0389] n=166 |
| rare_recall | -0.0171 [-0.0247, -0.0095] n=166 * |
| kl_human_model | -0.1361 [-0.1908, -0.0838] n=166 * |
| distinct_ast | -1.0711 [-1.5210, -0.6281] n=166 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
