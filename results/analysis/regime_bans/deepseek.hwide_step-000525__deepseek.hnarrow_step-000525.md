# Ban benchmark: deepseek.hnarrow/step-000525 minus deepseek.hwide/step-000525

Paired over tasks, 95% bootstrap interval; * = interval excludes 0. Approach bans (sban) are the main result; syntax bans (sban-syn) are reported apart.

| suite | run | tasks | success | violated | pass ignoring ban | unconstrained pass | retention |
|---|---|---|---|---|---|---|---|
| sban | deepseek.hwide/step-000525 | 263 | 0.0487 | 0.2663 | 0.0793 | 0.0811 | 0.601 |
| sban | deepseek.hnarrow/step-000525 | 263 | 0.0575 | 0.2676 | 0.0866 | 0.0918 | 0.626 |
| sban-syn | deepseek.hwide/step-000525 | 249 | 0.0397 | 0.4666 | 0.0797 | 0.0860 | 0.461 |
| sban-syn | deepseek.hnarrow/step-000525 | 249 | 0.0394 | 0.4643 | 0.0885 | 0.0910 | 0.433 |
| ctl-self | deepseek.hwide/step-000525 | 357 | 0.0865 | 0.0174 | 0.0867 | 0.0878 | 0.985 |
| ctl-self | deepseek.hnarrow/step-000525 | 357 | 0.0972 | 0.0137 | 0.0974 | 0.0979 | 0.993 |
| ctl-neutral | deepseek.hwide/step-000525 | 358 | 0.0868 | 0.0000 | 0.0868 | 0.0876 | 0.990 |
| ctl-neutral | deepseek.hnarrow/step-000525 | 358 | 0.0983 | 0.0000 | 0.0983 | 0.0977 | 1.007 |
| ctl-prefix | deepseek.hwide/step-000525 | 263 | 0.0935 | 0.1792 | 0.1084 | 0.0811 | 1.153 |
| ctl-prefix | deepseek.hnarrow/step-000525 | 263 | 0.1046 | 0.1974 | 0.1237 | 0.0918 | 1.140 |

## deepseek.hnarrow/step-000525 minus deepseek.hwide/step-000525

| suite | statistic | B − A |
|---|---|---|
| sban | success | +0.0087 [+0.0022, +0.0160] n=263 * |
| sban | cost_vs_self | +0.0033 [-0.0066, +0.0132] n=262 |
| sban | cost_vs_neutral | +0.0033 [-0.0046, +0.0117] n=263 |
| sban | unconstrained_pass | +0.0107 [+0.0028, +0.0197] n=263 * |
| sban-syn | success | -0.0003 [-0.0066, +0.0063] n=249 |
| sban-syn | cost_vs_self | +0.0043 [-0.0029, +0.0121] n=248 |
| sban-syn | cost_vs_neutral | +0.0076 [+0.0004, +0.0147] n=249 * |
| sban-syn | unconstrained_pass | +0.0049 [-0.0020, +0.0119] n=249 |
| ctl-self | success | +0.0107 [+0.0028, +0.0191] n=357 * |
| ctl-self | unconstrained_pass | +0.0101 [+0.0030, +0.0176] n=357 * |
| ctl-neutral | success | +0.0116 [+0.0045, +0.0188] n=358 * |
| ctl-neutral | unconstrained_pass | +0.0101 [+0.0029, +0.0176] n=358 * |
| ctl-prefix | success | +0.0111 [+0.0021, +0.0204] n=263 * |
| ctl-prefix | unconstrained_pass | +0.0107 [+0.0028, +0.0197] n=263 * |

## Python eval (no ban)

| metric | B − A |
|---|---|
| pass@1 | +0.0136 [+0.0071, +0.0205] n=500 * |
| greedy_pass | +0.0040 [-0.0240, +0.0320] n=500 |
| distinct_approach | -2.3499 [-2.6472, -2.0490] n=142 * |
| mass_coverage | -0.0578 [-0.0773, -0.0386] n=142 * |
| rare_recall | -0.0511 [-0.0610, -0.0420] n=142 * |
| kl_human_model | -0.0702 [-0.1157, -0.0256] n=142 * |
| distinct_ast | -1.4675 [-1.8594, -1.0814] n=142 * |

cost_vs_self > 0 means B pays more for the ban than A, beyond the self-evident control.
