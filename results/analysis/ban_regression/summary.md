# Piece 3: does diversity predict success under a ban?

Mixed-effects logistic regression; coefficients are log-odds per SD with 95% intervals, * = excludes 0. Diversity = distinct_approach among 10 correct programs of half A unless stated. See the script for the model.

## Main models

| model | pairs / tasks | diversity | pass rate | confidence |
|---|---|---|---|---|
| sban prompted | 524 / 93 | +0.036 [-0.072, +0.143] | +0.915 [+0.809, +1.021] * | +0.052 [-0.024, +0.128] |
| sban-syn prompted | 514 / 93 | +0.112 [-0.015, +0.238] | +0.907 [+0.777, +1.037] * | +0.025 [-0.061, +0.111] |
| ctl-self prompted | 773 / 137 | -0.037 [-0.078, +0.004] | +1.246 [+1.203, +1.289] * | +0.026 [-0.010, +0.061] |
| ctl-neutral prompted | 773 / 137 | +0.006 [-0.023, +0.035] | +1.322 [+1.291, +1.354] * | -0.011 [-0.038, +0.016] |
| ctl-prefix prompted | 524 / 93 | -0.065 [-0.267, +0.138] | +0.638 [+0.435, +0.841] * | -0.018 [-0.150, +0.114] |
| sban filtered | 524 / 93 | -0.005 [-0.119, +0.110] | +0.895 [+0.783, +1.008] * | +0.012 [-0.068, +0.092] |
| sban-syn filtered | 514 / 93 | -0.038 [-0.168, +0.092] | +0.662 [+0.527, +0.797] * | -0.032 [-0.123, +0.058] |

## Beyond the harmless-constraint control

| model | pairs / tasks | diversity under control | ban:diversity |
|---|---|---|---|
| sban vs ctl-neutral | 1048 / 93 | -0.026 [-0.106, +0.054] | +0.039 [-0.072, +0.151] |
| sban vs ctl-self | 1048 / 93 | -0.025 [-0.108, +0.057] | +0.034 [-0.076, +0.144] |
| sban vs ctl-self approach_entropy | 1048 / 93 | -0.016 [-0.094, +0.062] | +0.048 [-0.060, +0.156] |
| sban vs ctl-self distinct_ast | 1048 / 93 | -0.046 [-0.119, +0.027] | +0.124 [+0.025, +0.224] * |
| sban vs ctl-self m=20 | 786 / 74 | -0.054 [-0.149, +0.040] | +0.056 [-0.073, +0.185] |
| sban vs ctl-self mass_coverage | 1048 / 93 | +0.058 [-0.022, +0.139] | -0.096 [-0.206, +0.013] |
| sban vs ctl-self rare_recall | 1048 / 93 | -0.009 [-0.073, +0.056] | +0.097 [+0.010, +0.185] * |
| sban-syn vs ctl-neutral | 1028 / 93 | +0.008 [-0.074, +0.090] | +0.085 [-0.035, +0.205] |
| sban-syn vs ctl-self | 1028 / 93 | -0.022 [-0.108, +0.064] | +0.118 [-0.012, +0.247] |

## Between tasks and within a task (across models)

| model | pairs / tasks | between tasks | within task |
|---|---|---|---|
| sban filtered split | 524 / 93 | -0.037 [-0.262, +0.188] | +0.005 [-0.124, +0.133] |
| sban prompted split | 524 / 93 | -0.054 [-0.242, +0.134] | +0.073 [-0.052, +0.197] |
| sban-syn filtered split | 514 / 93 | +0.056 [-0.239, +0.351] | -0.058 [-0.200, +0.084] |
| sban-syn prompted split | 514 / 93 | +0.183 [-0.086, +0.452] | +0.095 [-0.044, +0.233] |

## Checks (sban, prompted)

| model | pairs / tasks | diversity | pass rate | confidence |
|---|---|---|---|---|
| sban prompted approach_entropy | 524 / 93 | +0.056 [-0.046, +0.159] | +0.921 [+0.816, +1.026] * | +0.055 [-0.021, +0.130] |
| sban prompted distinct_ast | 524 / 93 | +0.088 [-0.009, +0.185] | +0.937 [+0.831, +1.043] * | +0.058 [-0.017, +0.134] |
| sban prompted m=20 | 393 / 74 | +0.021 [-0.107, +0.149] | +0.709 [+0.597, +0.822] * | +0.071 [-0.015, +0.157] |
| sban prompted mass_coverage | 524 / 93 | -0.005 [-0.114, +0.103] | +0.903 [+0.804, +1.002] * | +0.048 [-0.028, +0.124] |
| sban prompted only deepseek | 188 / 79 | -0.094 [-0.250, +0.063] | +0.876 [+0.716, +1.035] * | +0.045 [-0.076, +0.167] |
| sban prompted only qwen | 336 / 90 | +0.087 [-0.044, +0.217] | +0.943 [+0.812, +1.074] * | +0.025 [-0.068, +0.119] |
| sban prompted rare_recall | 524 / 93 | +0.096 [+0.012, +0.180] * | +0.930 [+0.828, +1.031] * | +0.065 [-0.011, +0.142] |
| sban prompted without deepseek.hnarrow/step-000525 | 465 / 92 | +0.055 [-0.058, +0.168] | +0.929 [+0.817, +1.041] * | +0.054 [-0.026, +0.134] |
| sban prompted without deepseek.hwide/step-000525 | 466 / 93 | +0.063 [-0.056, +0.182] | +0.954 [+0.842, +1.067] * | +0.035 [-0.045, +0.116] |
| sban prompted without deepseek/base | 453 / 91 | +0.027 [-0.086, +0.141] | +0.882 [+0.767, +0.997] * | +0.049 [-0.036, +0.134] |
| sban prompted without qwen-pt/base | 475 / 93 | +0.025 [-0.088, +0.138] | +0.911 [+0.792, +1.030] * | +0.018 [-0.063, +0.099] |
| sban prompted without qwen.hnarrow/step-000528 | 452 / 91 | +0.016 [-0.097, +0.129] | +0.912 [+0.802, +1.021] * | +0.042 [-0.037, +0.122] |
| sban prompted without qwen.hwide/step-000528 | 455 / 93 | +0.032 [-0.084, +0.148] | +0.906 [+0.794, +1.018] * | +0.062 [-0.021, +0.145] |
| sban prompted without qwen/base | 448 / 90 | -0.005 [-0.117, +0.106] | +0.925 [+0.816, +1.033] * | +0.066 [-0.015, +0.148] |
| sban prompted without qwen/step-001119 | 454 / 92 | +0.040 [-0.078, +0.158] | +0.903 [+0.788, +1.017] * | +0.075 [-0.008, +0.158] |

## One point per condition (tasks measurable in every condition of the family)

| condition | tasks | diversity | pass@1 | ban success | self control | ban / control |
|---|---|---|---|---|---|---|
| qwen-pt/base | 44 | 5.56 | 0.269 | 0.141 | 0.217 | 0.651 |
| qwen.hnarrow/step-000528 | 44 | 3.86 | 0.577 | 0.327 | 0.573 | 0.570 |
| qwen.hwide/step-000528 | 44 | 5.05 | 0.557 | 0.326 | 0.529 | 0.617 |
| qwen/base | 44 | 4.28 | 0.567 | 0.330 | 0.514 | 0.642 |
| qwen/step-001119 | 44 | 5.26 | 0.512 | 0.307 | 0.501 | 0.613 |
| deepseek.hnarrow/step-000525 | 50 | 4.09 | 0.426 | 0.266 | 0.411 | 0.646 |
| deepseek.hwide/step-000525 | 50 | 5.76 | 0.378 | 0.226 | 0.361 | 0.625 |
| deepseek/base | 50 | 4.42 | 0.496 | 0.307 | 0.476 | 0.645 |
