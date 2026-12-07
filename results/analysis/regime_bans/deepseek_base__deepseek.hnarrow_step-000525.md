# Ban benchmark: deepseek.hnarrow/step-000525 minus deepseek/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | deepseek/base | 263 | 0.0708 | 0.2624 | 0.1041 | 0.0340 | 2.084 |
| sban | deepseek.hnarrow/step-000525 | 263 | 0.0575 | 0.2676 | 0.0866 | 0.0918 | 0.626 |
| sban-syn | deepseek/base | 249 | 0.0558 | 0.4499 | 0.1136 | 0.0328 | 1.700 |
| sban-syn | deepseek.hnarrow/step-000525 | 249 | 0.0394 | 0.4643 | 0.0885 | 0.0910 | 0.433 |
| ctl-self | deepseek/base | 357 | 0.1191 | 0.0169 | 0.1194 | 0.0381 | 3.127 |
| ctl-self | deepseek.hnarrow/step-000525 | 357 | 0.0972 | 0.0137 | 0.0974 | 0.0979 | 0.993 |
| ctl-neutral | deepseek/base | 358 | 0.1242 | 0.0000 | 0.1242 | 0.0380 | 3.268 |
| ctl-neutral | deepseek.hnarrow/step-000525 | 358 | 0.0983 | 0.0000 | 0.0983 | 0.0977 | 1.007 |
| ctl-prefix | deepseek/base | 263 | 0.1047 | 0.1976 | 0.1261 | 0.0340 | 3.080 |
| ctl-prefix | deepseek.hnarrow/step-000525 | 263 | 0.1046 | 0.1974 | 0.1237 | 0.0918 | 1.140 |

## deepseek.hnarrow/step-000525 minus deepseek/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0134 [-0.0258, -0.0017] n=263 * |
| sban | cost_vs_self | -0.0042 [-0.0156, +0.0070] n=262 |
| sban | cost_vs_neutral | -0.0093 [-0.0201, +0.0021] n=263 |
| sban | unconstrained_pass | +0.0578 [+0.0400, +0.0768] n=263 * |
| sban-syn | success | -0.0164 [-0.0275, -0.0062] n=249 * |
| sban-syn | cost_vs_self | -0.0088 [-0.0219, +0.0037] n=248 |
| sban-syn | cost_vs_neutral | -0.0112 [-0.0236, +0.0008] n=249 |
| sban-syn | unconstrained_pass | +0.0581 [+0.0403, +0.0778] n=249 * |
| ctl-self | success | -0.0219 [-0.0338, -0.0101] n=357 * |
| ctl-self | unconstrained_pass | +0.0598 [+0.0441, +0.0760] n=357 * |
| ctl-neutral | success | -0.0258 [-0.0379, -0.0145] n=358 * |
| ctl-neutral | unconstrained_pass | +0.0597 [+0.0443, +0.0759] n=358 * |
| ctl-prefix | success | -0.0001 [-0.0136, +0.0140] n=263 |
| ctl-prefix | unconstrained_pass | +0.0578 [+0.0400, +0.0768] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | +0.0858 [+0.0696, +0.1031] n=500 * |
| greedy_pass | +0.0780 [+0.0440, +0.1140] n=500 * |
| distinct_approach | -1.4133 [-2.1150, -0.6925] n=72 * |
| mass_coverage | +0.0600 [+0.0238, +0.1021] n=72 * |
| rare_recall | -0.0344 [-0.0513, -0.0189] n=72 * |
| kl_human_model | -0.2516 [-0.3510, -0.1658] n=72 * |
| distinct_ast | -2.5050 [-3.3668, -1.6350] n=72 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
