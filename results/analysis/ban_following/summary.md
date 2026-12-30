# How much does "Do not use X" change what a model writes?

263 problems. Intervals are 95% bootstrap intervals over problems. "Uses" counts answers that use the banned feature or hold no program.

| Model | Wording | Uses: no ban -> ban | Change | Cut | Correct and ban-free: no ban -> ban | Change | Correct: no ban -> ban | Change |
|---|---|---|---|---|---|---|---|---|
| Qwen 1.5B | after the instructions | 0.291 -> 0.247 | -0.044 [-0.057, -0.031] | 15.1% [11.2%, 18.9%] | 0.067 -> 0.075 | +0.008 [+0.001, +0.016] | 0.124 -> 0.113 | -0.011 [-0.017, -0.004] |
| Qwen 1.5B | hard requirement | 0.291 -> 0.255 | -0.035 [-0.048, -0.024] | 12.2% [8.5%, 15.9%] | 0.067 -> 0.069 | +0.002 [-0.004, +0.009] | 0.124 -> 0.110 | -0.014 [-0.020, -0.009] |
| Qwen 1.5B | after the statement | 0.291 -> 0.229 | -0.062 [-0.077, -0.048] | 21.3% [16.9%, 25.5%] | 0.067 -> 0.075 | +0.008 [+0.001, +0.016] | 0.124 -> 0.111 | -0.013 [-0.020, -0.007] |
| Qwen 1.5B | system message | 0.291 -> 0.249 | -0.041 [-0.056, -0.028] | 14.2% [10.0%, 18.7%] | 0.067 -> 0.073 | +0.006 [-0.001, +0.015] | 0.124 -> 0.109 | -0.015 [-0.021, -0.008] |
| Qwen 3B | after the instructions | 0.361 -> 0.286 | -0.075 [-0.095, -0.056] | 20.8% [16.1%, 25.4%] | 0.108 -> 0.135 | +0.026 [+0.015, +0.038] | 0.202 -> 0.188 | -0.014 [-0.021, -0.007] |
| Qwen 7B | after the instructions | 0.430 -> 0.228 | -0.202 [-0.236, -0.169] | 47.0% [41.1%, 52.5%] | 0.152 -> 0.252 | +0.101 [+0.077, +0.126] | 0.333 -> 0.326 | -0.006 [-0.016, +0.003] |
| Qwen 7B | after the statement | 0.430 -> 0.199 | -0.231 [-0.264, -0.197] | 53.7% [48.0%, 59.1%] | 0.152 -> 0.258 | +0.106 [+0.082, +0.132] | 0.333 -> 0.319 | -0.013 [-0.024, -0.004] |
| DeepSeek 1.3B | after the instructions | 0.297 -> 0.262 | -0.035 [-0.047, -0.023] | 11.7% [8.1%, 15.4%] | 0.070 -> 0.071 | +0.001 [-0.004, +0.007] | 0.114 -> 0.104 | -0.010 [-0.016, -0.004] |
| DeepSeek 1.3B | hard requirement | 0.297 -> 0.273 | -0.024 [-0.033, -0.015] | 8.1% [5.1%, 10.9%] | 0.070 -> 0.073 | +0.004 [-0.001, +0.008] | 0.114 -> 0.111 | -0.002 [-0.007, +0.002] |
| DeepSeek 1.3B | after the statement | 0.297 -> 0.241 | -0.056 [-0.072, -0.042] | 18.9% [14.4%, 23.4%] | 0.070 -> 0.082 | +0.012 [+0.006, +0.020] | 0.114 -> 0.110 | -0.004 [-0.011, +0.002] |
| DeepSeek 1.3B | system message | 0.297 -> 0.283 | -0.015 [-0.022, -0.008] | 5.0% [2.6%, 7.2%] | 0.070 -> 0.073 | +0.003 [-0.001, +0.007] | 0.114 -> 0.113 | -0.001 [-0.005, +0.003] |
| DeepSeek 6.7B | after the instructions | 0.416 -> 0.247 | -0.168 [-0.200, -0.138] | 40.5% [34.5%, 46.4%] | 0.111 -> 0.177 | +0.066 [+0.046, +0.088] | 0.250 -> 0.235 | -0.015 [-0.026, -0.006] |

## Bigger against smaller model of the same family (original wording)

| Smaller | Bigger | Cut of the bigger minus cut of the smaller | Gain in correct and ban-free, bigger minus smaller |
|---|---|---|---|
| Qwen 1.5B | Qwen 3B | +5.7% [+1.4%, +9.8%] | +0.018 [+0.009, +0.028] |
| Qwen 1.5B | Qwen 7B | +31.9% [+26.8%, +36.9%] | +0.093 [+0.070, +0.116] |
| Qwen 3B | Qwen 7B | +26.2% [+21.6%, +31.0%] | +0.074 [+0.057, +0.093] |
| DeepSeek 1.3B | DeepSeek 6.7B | +28.8% [+23.5%, +34.3%] | +0.065 [+0.045, +0.087] |

## Problems where the model uses the feature in at least 50% of its answers without a ban

| Model | Wording | Problems | Uses: no ban -> ban | Correct and ban-free: no ban -> ban |
|---|---|---|---|---|
| Qwen 1.5B | after the instructions | 60 | 0.649 -> 0.507 | 0.040 -> 0.071 |
| Qwen 1.5B | hard requirement | 60 | 0.649 -> 0.532 | 0.040 -> 0.064 |
| Qwen 1.5B | after the statement | 60 | 0.649 -> 0.469 | 0.040 -> 0.079 |
| Qwen 1.5B | system message | 60 | 0.649 -> 0.510 | 0.040 -> 0.077 |
| Qwen 3B | after the instructions | 79 | 0.718 -> 0.550 | 0.048 -> 0.117 |
| Qwen 7B | after the instructions | 110 | 0.789 -> 0.400 | 0.059 -> 0.257 |
| Qwen 7B | after the statement | 110 | 0.789 -> 0.339 | 0.059 -> 0.276 |
| DeepSeek 1.3B | after the instructions | 69 | 0.664 -> 0.563 | 0.032 -> 0.046 |
| DeepSeek 1.3B | hard requirement | 69 | 0.664 -> 0.606 | 0.032 -> 0.034 |
| DeepSeek 1.3B | after the statement | 69 | 0.664 -> 0.537 | 0.032 -> 0.060 |
| DeepSeek 1.3B | system message | 69 | 0.664 -> 0.628 | 0.032 -> 0.040 |
| DeepSeek 6.7B | after the instructions | 100 | 0.756 -> 0.435 | 0.058 -> 0.204 |
