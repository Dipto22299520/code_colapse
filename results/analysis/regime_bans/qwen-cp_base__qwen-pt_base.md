# Ban benchmark: qwen-pt/base minus qwen-cp/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | qwen-cp/base | 263 | 0.0512 | 0.2100 | 0.0784 | 0.0985 | 0.519 |
| sban | qwen-pt/base | 263 | 0.0289 | 0.2358 | 0.0506 | 0.0539 | 0.536 |
| sban-syn | qwen-cp/base | 249 | 0.0439 | 0.3892 | 0.0786 | 0.0926 | 0.474 |
| sban-syn | qwen-pt/base | 249 | 0.0248 | 0.3860 | 0.0451 | 0.0516 | 0.482 |
| ctl-self | qwen-cp/base | 357 | 0.0880 | 0.0193 | 0.0881 | 0.1028 | 0.855 |
| ctl-self | qwen-pt/base | 357 | 0.0467 | 0.0354 | 0.0469 | 0.0573 | 0.815 |
| ctl-neutral | qwen-cp/base | 358 | 0.1218 | 0.0000 | 0.1218 | 0.1026 | 1.187 |
| ctl-neutral | qwen-pt/base | 358 | 0.0655 | 0.0000 | 0.0655 | 0.0571 | 1.147 |
| ctl-prefix | qwen-cp/base | 263 | 0.1009 | 0.1483 | 0.1206 | 0.0985 | 1.025 |
| ctl-prefix | qwen-pt/base | 263 | 0.0894 | 0.1663 | 0.1047 | 0.0539 | 1.659 |

## qwen-pt/base minus qwen-cp/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0223 [-0.0297, -0.0153] n=263 * |
| sban | cost_vs_self | -0.0175 [-0.0272, -0.0087] n=262 * |
| sban | cost_vs_neutral | -0.0312 [-0.0425, -0.0209] n=263 * |
| sban | unconstrained_pass | -0.0446 [-0.0549, -0.0347] n=263 * |
| sban-syn | success | -0.0191 [-0.0267, -0.0124] n=249 * |
| sban-syn | cost_vs_self | -0.0176 [-0.0261, -0.0100] n=248 * |
| sban-syn | cost_vs_neutral | -0.0331 [-0.0444, -0.0227] n=249 * |
| sban-syn | unconstrained_pass | -0.0410 [-0.0510, -0.0318] n=249 * |
| ctl-self | success | -0.0413 [-0.0507, -0.0325] n=357 * |
| ctl-self | unconstrained_pass | -0.0456 [-0.0545, -0.0369] n=357 * |
| ctl-neutral | success | -0.0563 [-0.0686, -0.0446] n=358 * |
| ctl-neutral | unconstrained_pass | -0.0454 [-0.0543, -0.0369] n=358 * |
| ctl-prefix | success | -0.0115 [-0.0191, -0.0045] n=263 * |
| ctl-prefix | unconstrained_pass | -0.0446 [-0.0549, -0.0347] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.0601 [-0.0692, -0.0515] n=500 * |
| greedy_pass | -0.0380 [-0.0700, -0.0060] n=500 * |
| distinct_approach | +2.0613 [+1.7867, +2.3397] n=134 * |
| mass_coverage | +0.0259 [+0.0109, +0.0423] n=134 * |
| rare_recall | +0.0498 [+0.0425, +0.0575] n=134 * |
| kl_human_model | +0.0573 [+0.0221, +0.0908] n=134 * |
| distinct_ast | +2.2509 [+1.8760, +2.6299] n=134 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
