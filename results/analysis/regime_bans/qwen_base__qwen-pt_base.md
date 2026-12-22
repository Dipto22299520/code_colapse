# Ban benchmark: qwen-pt/base minus qwen/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | qwen/base | 263 | 0.0747 | 0.2470 | 0.1135 | 0.1241 | 0.602 |
| sban | qwen-pt/base | 263 | 0.0289 | 0.2358 | 0.0506 | 0.0539 | 0.536 |
| sban-syn | qwen/base | 249 | 0.0621 | 0.3761 | 0.1048 | 0.1199 | 0.518 |
| sban-syn | qwen-pt/base | 249 | 0.0248 | 0.3860 | 0.0451 | 0.0516 | 0.482 |
| ctl-self | qwen/base | 357 | 0.1234 | 0.0162 | 0.1237 | 0.1314 | 0.939 |
| ctl-self | qwen-pt/base | 357 | 0.0467 | 0.0354 | 0.0469 | 0.0573 | 0.815 |
| ctl-neutral | qwen/base | 358 | 0.1267 | 0.0000 | 0.1267 | 0.1310 | 0.967 |
| ctl-neutral | qwen-pt/base | 358 | 0.0655 | 0.0000 | 0.0655 | 0.0571 | 1.147 |
| ctl-prefix | qwen/base | 263 | 0.1125 | 0.1633 | 0.1384 | 0.1241 | 0.906 |
| ctl-prefix | qwen-pt/base | 263 | 0.0894 | 0.1663 | 0.1047 | 0.0539 | 1.659 |

## qwen-pt/base minus qwen/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0458 [-0.0595, -0.0332] n=263 * |
| sban | cost_vs_self | -0.0240 [-0.0365, -0.0125] n=262 * |
| sban | cost_vs_neutral | -0.0118 [-0.0247, +0.0008] n=263 |
| sban | unconstrained_pass | -0.0702 [-0.0855, -0.0555] n=263 * |
| sban-syn | success | -0.0372 [-0.0488, -0.0262] n=249 * |
| sban-syn | cost_vs_self | -0.0353 [-0.0487, -0.0231] n=248 * |
| sban-syn | cost_vs_neutral | -0.0198 [-0.0320, -0.0087] n=249 * |
| sban-syn | unconstrained_pass | -0.0683 [-0.0833, -0.0537] n=249 * |
| ctl-self | success | -0.0768 [-0.0915, -0.0628] n=357 * |
| ctl-self | unconstrained_pass | -0.0741 [-0.0875, -0.0611] n=357 * |
| ctl-neutral | success | -0.0611 [-0.0741, -0.0489] n=358 * |
| ctl-neutral | unconstrained_pass | -0.0739 [-0.0872, -0.0612] n=358 * |
| ctl-prefix | success | -0.0231 [-0.0325, -0.0141] n=263 * |
| ctl-prefix | unconstrained_pass | -0.0702 [-0.0855, -0.0555] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.0938 [-0.1065, -0.0815] n=500 * |
| greedy_pass | -0.0460 [-0.0800, -0.0120] n=500 * |
| distinct_approach | +2.3915 [+2.0592, +2.7302] n=134 * |
| mass_coverage | +0.0572 [+0.0391, +0.0769] n=134 * |
| rare_recall | +0.0570 [+0.0483, +0.0664] n=134 * |
| kl_human_model | -0.0271 [-0.0743, +0.0185] n=134 |
| distinct_ast | +2.3736 [+1.9084, +2.8364] n=134 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
