# Piece 3: does diversity predict success under a ban?

Mixed-effects logistic regression; coefficients are log-odds per SD with 95% intervals, * = excludes 0. Diversity = distinct_approach among 10 correct programs of half A unless stated. See the script for the model.

## Main models

| model | pairs / tasks | diversity | pass rate | confidence |
|---|---|---|---|---|
| sban prompted | 696 / 95 | +0.050 [-0.045, +0.146] | +0.915 [+0.825, +1.005] * | +0.067 [+0.002, +0.133] * |
| sban-syn prompted | 681 / 94 | +0.091 [-0.023, +0.204] | +0.954 [+0.843, +1.065] * | +0.002 [-0.074, +0.078] |
| ctl-self prompted | 1023 / 139 | -0.035 [-0.071, +0.002] | +1.221 [+1.183, +1.258] * | +0.009 [-0.022, +0.040] |
| ctl-neutral prompted | 1023 / 139 | -0.001 [-0.028, +0.025] | +1.313 [+1.284, +1.342] * | -0.002 [-0.028, +0.024] |
| ctl-prefix prompted | 696 / 95 | -0.015 [-0.189, +0.158] | +0.647 [+0.480, +0.814] * | -0.013 [-0.125, +0.099] |
| sban filtered | 696 / 95 | -0.007 [-0.106, +0.093] | +0.829 [+0.735, +0.923] * | +0.031 [-0.036, +0.099] |
| sban-syn filtered | 681 / 94 | -0.055 [-0.170, +0.060] | +0.707 [+0.593, +0.821] * | -0.043 [-0.120, +0.035] |

## Beyond the harmless-constraint control

| model | pairs / tasks | diversity under control | ban:diversity |
|---|---|---|---|
| sban vs ctl-neutral | 1392 / 95 | -0.048 [-0.116, +0.021] | +0.088 [-0.009, +0.186] |
| sban vs ctl-self | 1392 / 95 | -0.031 [-0.112, +0.050] | +0.068 [-0.030, +0.167] |
| sban vs ctl-self approach_entropy | 1392 / 95 | -0.029 [-0.100, +0.041] | +0.070 [-0.026, +0.167] |
| sban vs ctl-self distinct_ast | 1392 / 95 | -0.040 [-0.101, +0.020] | +0.088 [+0.002, +0.173] * |
| sban vs ctl-self m=20 | 1032 / 76 | -0.068 [-0.154, +0.018] | +0.083 [-0.033, +0.200] |
| sban vs ctl-self mass_coverage | 1392 / 95 | +0.063 [-0.010, +0.136] | -0.095 [-0.201, +0.010] |
| sban vs ctl-self rare_recall | 1392 / 95 | -0.023 [-0.080, +0.034] | +0.097 [+0.017, +0.177] * |
| sban-syn vs ctl-neutral | 1362 / 94 | -0.036 [-0.111, +0.039] | +0.113 [+0.002, +0.225] * |
| sban-syn vs ctl-self | 1362 / 94 | -0.023 [-0.102, +0.057] | +0.094 [-0.014, +0.202] |

## Between tasks and within a task (across models)

| model | pairs / tasks | between tasks | within task |
|---|---|---|---|
| sban filtered split | 696 / 95 | -0.063 [-0.281, +0.155] | +0.006 [-0.103, +0.116] |
| sban prompted split | 696 / 95 | -0.039 [-0.221, +0.143] | +0.081 [-0.027, +0.189] |
| sban-syn filtered split | 681 / 94 | +0.083 [-0.210, +0.375] | -0.077 [-0.200, +0.046] |
| sban-syn prompted split | 681 / 94 | +0.179 [-0.078, +0.436] | +0.073 [-0.050, +0.196] |

## Checks (sban, prompted)

| model | pairs / tasks | diversity | pass rate | confidence |
|---|---|---|---|---|
| sban prompted approach_entropy | 696 / 95 | +0.070 [-0.021, +0.161] | +0.921 [+0.833, +1.010] * | +0.070 [+0.005, +0.135] * |
| sban prompted distinct_ast | 696 / 95 | +0.054 [-0.024, +0.133] | +0.921 [+0.831, +1.011] * | +0.068 [+0.003, +0.134] * |
| sban prompted m=20 | 516 / 76 | +0.042 [-0.070, +0.155] | +0.718 [+0.626, +0.811] * | +0.083 [+0.010, +0.156] * |
| sban prompted mass_coverage | 696 / 95 | +0.002 [-0.098, +0.101] | +0.896 [+0.811, +0.980] * | +0.064 [-0.002, +0.130] |
| sban prompted only deepseek | 286 / 81 | -0.010 [-0.141, +0.121] | +0.894 [+0.773, +1.016] * | +0.068 [-0.020, +0.157] |
| sban prompted only qwen | 410 / 91 | +0.061 [-0.064, +0.185] | +0.922 [+0.797, +1.047] * | +0.019 [-0.069, +0.106] |
| sban prompted rare_recall | 696 / 95 | +0.082 [+0.008, +0.156] * | +0.924 [+0.838, +1.011] * | +0.076 [+0.010, +0.141] * |
| sban prompted without deepseek-cp/base | 627 / 94 | +0.045 [-0.054, +0.144] | +0.901 [+0.807, +0.995] * | +0.053 [-0.016, +0.122] |
| sban prompted without deepseek-pt/base | 667 / 95 | +0.040 [-0.060, +0.139] | +0.923 [+0.826, +1.020] * | +0.064 [-0.005, +0.132] |
| sban prompted without deepseek.hnarrow/step-000525 | 637 / 94 | +0.056 [-0.045, +0.156] | +0.922 [+0.828, +1.016] * | +0.068 [-0.001, +0.136] |
| sban prompted without deepseek.hwide/step-000525 | 638 / 95 | +0.081 [-0.021, +0.183] | +0.948 [+0.855, +1.041] * | +0.060 [-0.008, +0.128] |
| sban prompted without deepseek/base | 625 / 94 | +0.040 [-0.060, +0.140] | +0.897 [+0.801, +0.993] * | +0.062 [-0.010, +0.134] |
| sban prompted without qwen-cp/base | 622 / 94 | +0.052 [-0.047, +0.151] | +0.918 [+0.825, +1.012] * | +0.072 [+0.003, +0.140] * |
| sban prompted without qwen-pt/base | 647 / 95 | +0.044 [-0.056, +0.143] | +0.925 [+0.828, +1.022] * | +0.051 [-0.018, +0.119] |
| sban prompted without qwen.hnarrow/step-000528 | 624 / 93 | +0.045 [-0.054, +0.145] | +0.913 [+0.821, +1.005] * | +0.057 [-0.011, +0.125] |
| sban prompted without qwen.hwide/step-000528 | 627 / 95 | +0.051 [-0.050, +0.152] | +0.906 [+0.813, +0.999] * | +0.075 [+0.006, +0.144] * |
| sban prompted without qwen/base | 620 / 93 | +0.024 [-0.074, +0.122] | +0.920 [+0.828, +1.011] * | +0.074 [+0.005, +0.142] * |
| sban prompted without qwen/step-001119 | 626 / 94 | +0.056 [-0.046, +0.158] | +0.903 [+0.809, +0.998] * | +0.087 [+0.018, +0.156] * |

## One point per condition (tasks measurable in every condition of the family)

| condition | tasks | diversity | pass@1 | ban success | self control | ban / control |
|---|---|---|---|---|---|---|
| qwen-cp/base | 44 | 4.62 | 0.460 | 0.233 | 0.393 | 0.592 |
| qwen-pt/base | 44 | 5.56 | 0.269 | 0.141 | 0.217 | 0.651 |
| qwen.hnarrow/step-000528 | 44 | 3.86 | 0.577 | 0.327 | 0.573 | 0.570 |
| qwen.hwide/step-000528 | 44 | 5.05 | 0.557 | 0.326 | 0.529 | 0.617 |
| qwen/base | 44 | 4.28 | 0.567 | 0.330 | 0.514 | 0.642 |
| qwen/step-001119 | 44 | 5.26 | 0.512 | 0.307 | 0.501 | 0.613 |
| deepseek-cp/base | 28 | 4.05 | 0.620 | 0.419 | 0.584 | 0.718 |
| deepseek-pt/base | 28 | 5.42 | 0.216 | 0.145 | 0.181 | 0.797 |
| deepseek.hnarrow/step-000525 | 28 | 3.16 | 0.580 | 0.357 | 0.565 | 0.631 |
| deepseek.hwide/step-000525 | 28 | 4.98 | 0.507 | 0.303 | 0.480 | 0.631 |
| deepseek/base | 28 | 3.65 | 0.674 | 0.409 | 0.641 | 0.638 |
