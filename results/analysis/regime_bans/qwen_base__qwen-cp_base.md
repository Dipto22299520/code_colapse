# Ban benchmark: qwen-cp/base minus qwen/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | qwen/base | 263 | 0.0747 | 0.2470 | 0.1135 | 0.1241 | 0.602 |
| sban | qwen-cp/base | 263 | 0.0512 | 0.2100 | 0.0784 | 0.0985 | 0.519 |
| sban-syn | qwen/base | 249 | 0.0621 | 0.3761 | 0.1048 | 0.1199 | 0.518 |
| sban-syn | qwen-cp/base | 249 | 0.0439 | 0.3892 | 0.0786 | 0.0926 | 0.474 |
| ctl-self | qwen/base | 357 | 0.1234 | 0.0162 | 0.1237 | 0.1314 | 0.939 |
| ctl-self | qwen-cp/base | 357 | 0.0880 | 0.0193 | 0.0881 | 0.1028 | 0.855 |
| ctl-neutral | qwen/base | 358 | 0.1267 | 0.0000 | 0.1267 | 0.1310 | 0.967 |
| ctl-neutral | qwen-cp/base | 358 | 0.1218 | 0.0000 | 0.1218 | 0.1026 | 1.187 |
| ctl-prefix | qwen/base | 263 | 0.1125 | 0.1633 | 0.1384 | 0.1241 | 0.906 |
| ctl-prefix | qwen-cp/base | 263 | 0.1009 | 0.1483 | 0.1206 | 0.0985 | 1.025 |

## qwen-cp/base minus qwen/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0235 [-0.0325, -0.0151] n=263 * |
| sban | cost_vs_self | -0.0064 [-0.0174, +0.0041] n=262 |
| sban | cost_vs_neutral | +0.0194 [+0.0090, +0.0305] n=263 * |
| sban | unconstrained_pass | -0.0256 [-0.0323, -0.0193] n=263 * |
| sban-syn | success | -0.0181 [-0.0254, -0.0113] n=249 * |
| sban-syn | cost_vs_self | -0.0177 [-0.0281, -0.0081] n=248 * |
| sban-syn | cost_vs_neutral | +0.0133 [+0.0034, +0.0235] n=249 * |
| sban-syn | unconstrained_pass | -0.0272 [-0.0348, -0.0202] n=249 * |
| ctl-self | success | -0.0355 [-0.0446, -0.0270] n=357 * |
| ctl-self | unconstrained_pass | -0.0286 [-0.0351, -0.0226] n=357 * |
| ctl-neutral | success | -0.0049 [-0.0113, +0.0014] n=358 |
| ctl-neutral | unconstrained_pass | -0.0285 [-0.0348, -0.0225] n=358 * |
| ctl-prefix | success | -0.0115 [-0.0181, -0.0052] n=263 * |
| ctl-prefix | unconstrained_pass | -0.0256 [-0.0323, -0.0193] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.0337 [-0.0399, -0.0276] n=500 * |
| greedy_pass | -0.0080 [-0.0400, +0.0240] n=500 |
| distinct_approach | +0.3987 [+0.1806, +0.6176] n=172 * |
| mass_coverage | +0.0207 [+0.0101, +0.0314] n=172 * |
| rare_recall | +0.0090 [+0.0042, +0.0140] n=172 * |
| kl_human_model | -0.0610 [-0.0902, -0.0339] n=172 * |
| distinct_ast | +0.0307 [-0.1913, +0.2533] n=172 |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
