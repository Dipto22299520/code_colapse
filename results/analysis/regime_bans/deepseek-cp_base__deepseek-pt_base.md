# Ban benchmark: deepseek-pt/base minus deepseek-cp/base

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | deepseek-cp/base | 263 | 0.0721 | 0.2347 | 0.0988 | 0.1066 | 0.677 |
| sban | deepseek-pt/base | 263 | 0.0203 | 0.1903 | 0.0276 | 0.0302 | 0.672 |
| sban-syn | deepseek-cp/base | 249 | 0.0530 | 0.4524 | 0.1051 | 0.1103 | 0.481 |
| sban-syn | deepseek-pt/base | 249 | 0.0118 | 0.3914 | 0.0275 | 0.0332 | 0.355 |
| ctl-self | deepseek-cp/base | 357 | 0.1110 | 0.0175 | 0.1115 | 0.1159 | 0.958 |
| ctl-self | deepseek-pt/base | 357 | 0.0312 | 0.0390 | 0.0315 | 0.0348 | 0.896 |
| ctl-neutral | deepseek-cp/base | 358 | 0.1156 | 0.0000 | 0.1156 | 0.1156 | 1.000 |
| ctl-neutral | deepseek-pt/base | 358 | 0.0365 | 0.0000 | 0.0365 | 0.0347 | 1.052 |
| ctl-prefix | deepseek-cp/base | 263 | 0.1008 | 0.1972 | 0.1215 | 0.1066 | 0.945 |
| ctl-prefix | deepseek-pt/base | 263 | 0.0725 | 0.1483 | 0.0818 | 0.0302 | 2.406 |

## deepseek-pt/base minus deepseek-cp/base

| suite | statistic | B − A |
|---|---|---|
| sban | success | -0.0519 [-0.0670, -0.0385] n=263 * |
| sban | cost_vs_self | -0.0209 [-0.0311, -0.0113] n=262 * |
| sban | cost_vs_neutral | -0.0226 [-0.0324, -0.0135] n=263 * |
| sban | unconstrained_pass | -0.0764 [-0.0952, -0.0590] n=263 * |
| sban-syn | success | -0.0412 [-0.0560, -0.0280] n=249 * |
| sban-syn | cost_vs_self | -0.0360 [-0.0488, -0.0241] n=248 * |
| sban-syn | cost_vs_neutral | -0.0325 [-0.0461, -0.0203] n=249 * |
| sban-syn | unconstrained_pass | -0.0771 [-0.0974, -0.0584] n=249 * |
| ctl-self | success | -0.0798 [-0.0958, -0.0639] n=357 * |
| ctl-self | unconstrained_pass | -0.0811 [-0.0979, -0.0648] n=357 * |
| ctl-neutral | success | -0.0791 [-0.0958, -0.0632] n=358 * |
| ctl-neutral | unconstrained_pass | -0.0809 [-0.0976, -0.0650] n=358 * |
| ctl-prefix | success | -0.0282 [-0.0422, -0.0149] n=263 * |
| ctl-prefix | unconstrained_pass | -0.0764 [-0.0952, -0.0590] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | -0.1039 [-0.1199, -0.0888] n=500 * |
| greedy_pass | -0.0540 [-0.0860, -0.0220] n=500 * |
| distinct_approach | +2.1162 [+1.6897, +2.5390] n=95 * |
| mass_coverage | +0.0522 [+0.0305, +0.0746] n=95 * |
| rare_recall | +0.0459 [+0.0348, +0.0577] n=95 * |
| kl_human_model | -0.0203 [-0.0743, +0.0298] n=95 |
| distinct_ast | +2.6693 [+2.0903, +3.2644] n=95 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
