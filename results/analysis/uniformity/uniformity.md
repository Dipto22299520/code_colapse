# How alike are the programs of code models and of people?

358 problems, no ban in the prompt. Every program that parses is used. Scores are means over pairs of programs, then over problems; intervals are 95% bootstrap intervals over problems. Model-written programs are parsed only.

## Whole approach (the measure used everywhere else in the project)

### How alike two programs are (Jaccard similarity of the approach sets)

| Source | Valid programs | Two of its own programs | minus two people | One of its programs and one person's | minus two people |
|---|---|---|---|---|---|
| People | | 0.377 [0.367, 0.388] | | | |
| Qwen 0.5B | 89.8% | 0.296 [0.285, 0.307] | -0.081 [-0.094, -0.069] | 0.239 [0.229, 0.248] | -0.138 [-0.148, -0.129] |
| Qwen 1.5B | 89.8% | 0.344 [0.330, 0.358] | -0.033 [-0.047, -0.019] | 0.266 [0.255, 0.277] | -0.111 [-0.121, -0.102] |
| Qwen 3B | 95.0% | 0.401 [0.384, 0.417] | +0.023 [+0.005, +0.041] | 0.284 [0.272, 0.296] | -0.093 [-0.104, -0.083] |
| Qwen 7B | 97.4% | 0.510 [0.493, 0.526] | +0.133 [+0.115, +0.149] | 0.311 [0.298, 0.323] | -0.066 [-0.077, -0.056] |
| DeepSeek 1.3B | 94.9% | 0.376 [0.361, 0.391] | -0.002 [-0.017, +0.013] | 0.270 [0.259, 0.281] | -0.107 [-0.117, -0.098] |
| DeepSeek 6.7B | 96.4% | 0.436 [0.418, 0.454] | +0.058 [+0.042, +0.075] | 0.302 [0.289, 0.315] | -0.075 [-0.085, -0.065] |

| Pair | Score | minus two people |
|---|---|---|
| Two people | 0.377 [0.367, 0.388] | |
| Two models of different families (8 pairs) | 0.330 [0.317, 0.344] | -0.047 [-0.061, -0.033] |
| Two models of the same family (7 pairs) | 0.329 [0.316, 0.342] | -0.049 [-0.062, -0.035] |
| Two different models (15 pairs) | 0.329 [0.316, 0.343] | -0.048 [-0.061, -0.034] |
| Two programs from a pool of the six models | 0.340 [0.327, 0.353] | -0.037 [-0.051, -0.024] |
| A model and a person | 0.279 [0.268, 0.289] | -0.099 [-0.108, -0.090] |

All pairs of sources (mean over problems):

| | People | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|---|
| People | 0.377 | 0.239 | 0.266 | 0.284 | 0.311 | 0.270 | 0.302 |
| Qwen 0.5B | 0.239 | 0.296 | 0.286 | 0.286 | 0.289 | 0.296 | 0.276 |
| Qwen 1.5B | 0.266 | 0.286 | 0.344 | 0.344 | 0.353 | 0.322 | 0.329 |
| Qwen 3B | 0.284 | 0.286 | 0.344 | 0.401 | 0.403 | 0.327 | 0.360 |
| Qwen 7B | 0.311 | 0.289 | 0.353 | 0.403 | 0.510 | 0.340 | 0.392 |
| DeepSeek 1.3B | 0.270 | 0.296 | 0.322 | 0.327 | 0.340 | 0.376 | 0.341 |
| DeepSeek 6.7B | 0.302 | 0.276 | 0.329 | 0.360 | 0.392 | 0.341 | 0.436 |

Correct programs only (problems where the source has at least 5 correct programs; people on the same problems):

| Source | Problems | Two of its own correct programs | minus two people | A correct program and a person's | minus two people | Two of its wrong programs | minus two people |
|---|---|---|---|---|---|---|---|
| Qwen 0.5B | 66 | 0.568 [0.509, 0.627] | +0.192 [+0.136, +0.247] | 0.326 [0.290, 0.364] | -0.050 [-0.081, -0.021] | 0.289 [0.279, 0.299] | -0.088 [-0.100, -0.076] |
| Qwen 1.5B | 155 | 0.519 [0.487, 0.552] | +0.142 [+0.112, +0.172] | 0.327 [0.304, 0.350] | -0.051 [-0.069, -0.033] | 0.324 [0.312, 0.335] | -0.054 [-0.067, -0.041] |
| Qwen 3B | 181 | 0.560 [0.531, 0.589] | +0.177 [+0.149, +0.206] | 0.336 [0.315, 0.357] | -0.047 [-0.064, -0.031] | 0.367 [0.352, 0.381] | -0.010 [-0.026, +0.005] |
| Qwen 7B | 239 | 0.598 [0.575, 0.620] | +0.217 [+0.196, +0.240] | 0.337 [0.319, 0.354] | -0.044 [-0.057, -0.031] | 0.481 [0.464, 0.498] | +0.106 [+0.089, +0.124] |
| DeepSeek 1.3B | 142 | 0.534 [0.497, 0.571] | +0.159 [+0.126, +0.192] | 0.335 [0.310, 0.360] | -0.041 [-0.060, -0.023] | 0.361 [0.348, 0.375] | -0.016 [-0.029, -0.002] |
| DeepSeek 6.7B | 206 | 0.565 [0.537, 0.593] | +0.184 [+0.160, +0.208] | 0.352 [0.331, 0.373] | -0.029 [-0.042, -0.015] | 0.398 [0.383, 0.412] | +0.022 [+0.008, +0.037] |
| Two models of different families | 202 | 0.468 [0.443, 0.495] | +0.089 [+0.065, +0.113] | | | | |

Correct programs, the same 63 problems for all six models: people 0.383 [0.357, 0.411]; Qwen 0.5B 0.569 [0.514, 0.627] (+0.186 [+0.132, +0.242]); Qwen 1.5B 0.555 [0.505, 0.604] (+0.172 [+0.125, +0.219]); Qwen 3B 0.603 [0.553, 0.653] (+0.220 [+0.170, +0.271]); Qwen 7B 0.638 [0.588, 0.686] (+0.255 [+0.209, +0.299]); DeepSeek 1.3B 0.569 [0.514, 0.625] (+0.186 [+0.138, +0.234]); DeepSeek 6.7B 0.585 [0.531, 0.640] (+0.202 [+0.153, +0.251]).

Correct programs, the same 122 problems for all five models: people 0.383 [0.363, 0.403]; Qwen 1.5B 0.540 [0.506, 0.575] (+0.157 [+0.126, +0.190]); Qwen 3B 0.575 [0.540, 0.611] (+0.192 [+0.159, +0.228]); Qwen 7B 0.626 [0.593, 0.660] (+0.243 [+0.213, +0.276]); DeepSeek 1.3B 0.543 [0.503, 0.583] (+0.160 [+0.127, +0.196]); DeepSeek 6.7B 0.575 [0.537, 0.612] (+0.192 [+0.161, +0.225]).

Bigger minus smaller model of the same family, paired by problem: Qwen 1.5B minus Qwen 0.5B: all programs +0.048 [+0.039, +0.058], correct programs -0.019 [-0.054, +0.015] (65 problems); Qwen 3B minus Qwen 1.5B: all programs +0.056 [+0.046, +0.067], correct programs +0.033 [+0.010, +0.054] (147 problems); Qwen 7B minus Qwen 3B: all programs +0.110 [+0.097, +0.122], correct programs +0.054 [+0.032, +0.075] (176 problems); Qwen 7B minus Qwen 1.5B: all programs +0.166 [+0.152, +0.179], correct programs +0.091 [+0.065, +0.116] (151 problems); DeepSeek 6.7B minus DeepSeek 1.3B: all programs +0.060 [+0.047, +0.074], correct programs +0.029 [-0.001, +0.060] (137 problems).

Under a ban (programs that obey it, against the people who do not use the feature):

| Source | Problems | Without a ban, all programs | With the ban, all programs | With the ban, obeying programs | minus people who avoid it |
|---|---|---|---|---|---|
| People who avoid the feature | 263 | | | 0.418 [0.403, 0.433] | |
| Qwen 1.5B | 263 | 0.346 [0.331, 0.362] | 0.336 [0.322, 0.351] | 0.363 [0.347, 0.380] | -0.055 [-0.073, -0.037] |
| Qwen 3B | 263 | 0.400 [0.380, 0.421] | 0.391 [0.374, 0.408] | 0.422 [0.402, 0.443] | +0.005 [-0.017, +0.025] |
| Qwen 7B | 263 | 0.511 [0.492, 0.532] | 0.502 [0.481, 0.523] | 0.527 [0.505, 0.550] | +0.109 [+0.087, +0.131] |
| DeepSeek 1.3B | 262 | 0.374 [0.358, 0.391] | 0.364 [0.349, 0.380] | 0.394 [0.376, 0.413] | -0.024 [-0.043, -0.004] |
| DeepSeek 6.7B | 263 | 0.427 [0.408, 0.447] | 0.430 [0.412, 0.447] | 0.447 [0.427, 0.467] | +0.029 [+0.009, +0.049] |
| Two models of different families | 263 | | | 0.369 [0.353, 0.386] | -0.049 [-0.067, -0.031] |

Change of "two of its own programs" from no ban to the ban (all programs): Qwen 1.5B -0.010 [-0.018, -0.002]; Qwen 3B -0.009 [-0.021, +0.002]; Qwen 7B -0.010 [-0.024, +0.005]; DeepSeek 1.3B -0.009 [-0.017, -0.002]; DeepSeek 6.7B +0.003 [-0.011, +0.017].

Programs that obey the ban and are correct (at least 5), minus people who avoid the feature: Qwen 1.5B 0.610 [0.552, 0.663] (+0.164 [+0.107, +0.219], 61 problems); Qwen 3B 0.611 [0.571, 0.653] (+0.162 [+0.116, +0.208], 87 problems); Qwen 7B 0.647 [0.616, 0.678] (+0.209 [+0.177, +0.242], 138 problems); DeepSeek 1.3B 0.673 [0.610, 0.735] (+0.207 [+0.141, +0.268], 54 problems); DeepSeek 6.7B 0.586 [0.549, 0.622] (+0.137 [+0.102, +0.173], 109 problems); two models of different families 0.546 [0.511, 0.582] (+0.092 [+0.056, +0.129], 103 problems).

### Chance that two programs have exactly the same approach

| Source | Valid programs | Two of its own programs | minus two people | One of its programs and one person's | minus two people |
|---|---|---|---|---|---|
| People | | 0.099 [0.088, 0.110] | | | |
| Qwen 0.5B | 89.8% | 0.072 [0.061, 0.084] | -0.027 [-0.037, -0.017] | 0.041 [0.034, 0.049] | -0.058 [-0.065, -0.051] |
| Qwen 1.5B | 89.8% | 0.101 [0.086, 0.117] | +0.002 [-0.010, +0.014] | 0.055 [0.045, 0.065] | -0.044 [-0.050, -0.038] |
| Qwen 3B | 95.0% | 0.138 [0.118, 0.159] | +0.039 [+0.023, +0.056] | 0.062 [0.052, 0.073] | -0.037 [-0.044, -0.031] |
| Qwen 7B | 97.4% | 0.199 [0.175, 0.222] | +0.100 [+0.082, +0.117] | 0.069 [0.058, 0.081] | -0.030 [-0.037, -0.023] |
| DeepSeek 1.3B | 94.9% | 0.113 [0.097, 0.131] | +0.014 [+0.001, +0.028] | 0.052 [0.043, 0.062] | -0.047 [-0.053, -0.040] |
| DeepSeek 6.7B | 96.4% | 0.155 [0.134, 0.177] | +0.056 [+0.040, +0.074] | 0.067 [0.055, 0.079] | -0.032 [-0.039, -0.026] |

| Pair | Score | minus two people |
|---|---|---|
| Two people | 0.099 [0.088, 0.110] | |
| Two models of different families (8 pairs) | 0.088 [0.074, 0.104] | -0.011 [-0.022, +0.000] |
| Two models of the same family (7 pairs) | 0.088 [0.074, 0.103] | -0.011 [-0.021, -0.001] |
| Two different models (15 pairs) | 0.088 [0.074, 0.103] | -0.011 [-0.022, -0.000] |
| Two programs from a pool of the six models | 0.095 [0.081, 0.110] | -0.004 [-0.015, +0.007] |
| A model and a person | 0.058 [0.048, 0.068] | -0.041 [-0.047, -0.036] |

All pairs of sources (mean over problems):

| | People | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|---|
| People | 0.099 | 0.041 | 0.055 | 0.062 | 0.069 | 0.052 | 0.067 |
| Qwen 0.5B | 0.041 | 0.072 | 0.068 | 0.070 | 0.062 | 0.070 | 0.059 |
| Qwen 1.5B | 0.055 | 0.068 | 0.101 | 0.101 | 0.096 | 0.085 | 0.090 |
| Qwen 3B | 0.062 | 0.070 | 0.101 | 0.138 | 0.128 | 0.089 | 0.108 |
| Qwen 7B | 0.069 | 0.062 | 0.096 | 0.128 | 0.199 | 0.086 | 0.117 |
| DeepSeek 1.3B | 0.052 | 0.070 | 0.085 | 0.089 | 0.086 | 0.113 | 0.089 |
| DeepSeek 6.7B | 0.067 | 0.059 | 0.090 | 0.108 | 0.117 | 0.089 | 0.155 |

Correct programs only (problems where the source has at least 5 correct programs; people on the same problems):

| Source | Problems | Two of its own correct programs | minus two people | A correct program and a person's | minus two people | Two of its wrong programs | minus two people |
|---|---|---|---|---|---|---|---|
| Qwen 0.5B | 66 | 0.387 [0.320, 0.453] | +0.193 [+0.129, +0.259] | 0.164 [0.130, 0.199] | -0.030 [-0.055, -0.006] | 0.065 [0.055, 0.075] | -0.034 [-0.043, -0.025] |
| Qwen 1.5B | 155 | 0.263 [0.228, 0.300] | +0.122 [+0.093, +0.152] | 0.117 [0.096, 0.139] | -0.024 [-0.037, -0.013] | 0.081 [0.069, 0.094] | -0.018 [-0.028, -0.008] |
| Qwen 3B | 181 | 0.284 [0.247, 0.321] | +0.152 [+0.122, +0.184] | 0.112 [0.092, 0.132] | -0.020 [-0.031, -0.009] | 0.101 [0.086, 0.117] | +0.006 [-0.007, +0.020] |
| Qwen 7B | 239 | 0.284 [0.252, 0.318] | +0.169 [+0.145, +0.195] | 0.092 [0.076, 0.110] | -0.023 [-0.032, -0.014] | 0.153 [0.133, 0.174] | +0.068 [+0.053, +0.086] |
| DeepSeek 1.3B | 142 | 0.313 [0.270, 0.358] | +0.168 [+0.130, +0.206] | 0.130 [0.106, 0.155] | -0.015 [-0.030, -0.002] | 0.096 [0.083, 0.111] | -0.003 [-0.014, +0.009] |
| DeepSeek 6.7B | 206 | 0.300 [0.264, 0.336] | +0.177 [+0.148, +0.207] | 0.112 [0.094, 0.132] | -0.011 [-0.021, -0.001] | 0.103 [0.088, 0.118] | +0.016 [+0.002, +0.031] |
| Two models of different families | 202 | 0.199 [0.170, 0.229] | +0.074 [+0.052, +0.098] | | | | |

Correct programs, the same 63 problems for all six models: people 0.198 [0.168, 0.231]; Qwen 0.5B 0.386 [0.320, 0.453] (+0.188 [+0.124, +0.253]); Qwen 1.5B 0.367 [0.306, 0.429] (+0.168 [+0.116, +0.222]); Qwen 3B 0.422 [0.358, 0.485] (+0.223 [+0.169, +0.281]); Qwen 7B 0.455 [0.391, 0.521] (+0.256 [+0.202, +0.311]); DeepSeek 1.3B 0.399 [0.331, 0.471] (+0.201 [+0.142, +0.263]); DeepSeek 6.7B 0.402 [0.336, 0.471] (+0.204 [+0.147, +0.263]).

Correct programs, the same 122 problems for all five models: people 0.159 [0.137, 0.182]; Qwen 1.5B 0.295 [0.254, 0.339] (+0.136 [+0.103, +0.173]); Qwen 3B 0.341 [0.296, 0.388] (+0.182 [+0.145, +0.220]); Qwen 7B 0.386 [0.339, 0.435] (+0.227 [+0.189, +0.266]); DeepSeek 1.3B 0.326 [0.277, 0.376] (+0.167 [+0.127, +0.207]); DeepSeek 6.7B 0.352 [0.306, 0.399] (+0.193 [+0.154, +0.233]).

Bigger minus smaller model of the same family, paired by problem: Qwen 1.5B minus Qwen 0.5B: all programs +0.029 [+0.021, +0.038], correct programs -0.027 [-0.070, +0.016] (65 problems); Qwen 3B minus Qwen 1.5B: all programs +0.037 [+0.027, +0.049], correct programs +0.039 [+0.014, +0.063] (147 problems); Qwen 7B minus Qwen 3B: all programs +0.061 [+0.048, +0.073], correct programs +0.043 [+0.018, +0.068] (176 problems); Qwen 7B minus Qwen 1.5B: all programs +0.098 [+0.083, +0.113], correct programs +0.084 [+0.056, +0.111] (151 problems); DeepSeek 6.7B minus DeepSeek 1.3B: all programs +0.042 [+0.027, +0.056], correct programs +0.022 [-0.013, +0.058] (137 problems).

Under a ban (programs that obey it, against the people who do not use the feature):

| Source | Problems | Without a ban, all programs | With the ban, all programs | With the ban, obeying programs | minus people who avoid it |
|---|---|---|---|---|---|
| People who avoid the feature | 263 | | | 0.141 [0.122, 0.161] | |
| Qwen 1.5B | 263 | 0.096 [0.078, 0.116] | 0.091 [0.075, 0.108] | 0.122 [0.102, 0.143] | -0.019 [-0.036, -0.001] |
| Qwen 3B | 263 | 0.132 [0.108, 0.157] | 0.110 [0.090, 0.130] | 0.147 [0.122, 0.172] | +0.006 [-0.014, +0.026] |
| Qwen 7B | 263 | 0.192 [0.165, 0.220] | 0.198 [0.171, 0.228] | 0.232 [0.202, 0.263] | +0.091 [+0.068, +0.114] |
| DeepSeek 1.3B | 262 | 0.106 [0.088, 0.127] | 0.097 [0.080, 0.115] | 0.136 [0.114, 0.160] | -0.005 [-0.025, +0.014] |
| DeepSeek 6.7B | 263 | 0.142 [0.118, 0.166] | 0.141 [0.119, 0.163] | 0.170 [0.145, 0.196] | +0.029 [+0.008, +0.050] |
| Two models of different families | 263 | | | 0.116 [0.097, 0.137] | -0.025 [-0.041, -0.008] |

Change of "two of its own programs" from no ban to the ban (all programs): Qwen 1.5B -0.005 [-0.013, +0.002]; Qwen 3B -0.023 [-0.034, -0.012]; Qwen 7B +0.007 [-0.008, +0.022]; DeepSeek 1.3B -0.009 [-0.016, -0.003]; DeepSeek 6.7B -0.001 [-0.014, +0.012].

Programs that obey the ban and are correct (at least 5), minus people who avoid the feature: Qwen 1.5B 0.401 [0.327, 0.474] (+0.175 [+0.107, +0.243], 61 problems); Qwen 3B 0.369 [0.314, 0.429] (+0.147 [+0.099, +0.198], 87 problems); Qwen 7B 0.358 [0.310, 0.408] (+0.180 [+0.141, +0.220], 138 problems); DeepSeek 1.3B 0.481 [0.395, 0.567] (+0.227 [+0.148, +0.302], 54 problems); DeepSeek 6.7B 0.358 [0.307, 0.409] (+0.152 [+0.109, +0.198], 109 problems); two models of different families 0.290 [0.242, 0.338] (+0.077 [+0.037, +0.117], 103 problems).

## Check: calls, modules and data structures only (syntax forms left out)

### How alike two programs are (Jaccard similarity of the approach sets)

| Source | Valid programs | Two of its own programs | minus two people | One of its programs and one person's | minus two people |
|---|---|---|---|---|---|
| People | | 0.347 [0.332, 0.362] | | | |
| Qwen 0.5B | 89.8% | 0.263 [0.248, 0.278] | -0.084 [-0.101, -0.068] | 0.202 [0.187, 0.217] | -0.145 [-0.158, -0.133] |
| Qwen 1.5B | 89.8% | 0.321 [0.302, 0.340] | -0.026 [-0.044, -0.008] | 0.231 [0.215, 0.247] | -0.116 [-0.129, -0.104] |
| Qwen 3B | 95.0% | 0.375 [0.354, 0.396] | +0.028 [+0.008, +0.048] | 0.248 [0.232, 0.265] | -0.099 [-0.113, -0.085] |
| Qwen 7B | 97.4% | 0.491 [0.469, 0.513] | +0.144 [+0.123, +0.165] | 0.283 [0.264, 0.301] | -0.064 [-0.078, -0.051] |
| DeepSeek 1.3B | 94.9% | 0.352 [0.333, 0.370] | +0.005 [-0.014, +0.023] | 0.232 [0.216, 0.248] | -0.115 [-0.128, -0.103] |
| DeepSeek 6.7B | 96.4% | 0.408 [0.387, 0.429] | +0.061 [+0.040, +0.082] | 0.261 [0.244, 0.278] | -0.086 [-0.100, -0.073] |

| Pair | Score | minus two people |
|---|---|---|
| Two people | 0.347 [0.332, 0.362] | |
| Two models of different families (8 pairs) | 0.303 [0.285, 0.320] | -0.044 [-0.061, -0.028] |
| Two models of the same family (7 pairs) | 0.304 [0.286, 0.320] | -0.044 [-0.060, -0.027] |
| Two different models (15 pairs) | 0.303 [0.286, 0.320] | -0.044 [-0.061, -0.028] |
| Two programs from a pool of the six models | 0.314 [0.297, 0.331] | -0.033 [-0.050, -0.017] |
| A model and a person | 0.243 [0.227, 0.258] | -0.104 [-0.116, -0.093] |

All pairs of sources (mean over problems):

| | People | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|---|
| People | 0.347 | 0.202 | 0.231 | 0.248 | 0.283 | 0.232 | 0.261 |
| Qwen 0.5B | 0.202 | 0.263 | 0.256 | 0.255 | 0.261 | 0.262 | 0.237 |
| Qwen 1.5B | 0.231 | 0.256 | 0.321 | 0.320 | 0.335 | 0.294 | 0.299 |
| Qwen 3B | 0.248 | 0.255 | 0.320 | 0.375 | 0.384 | 0.302 | 0.332 |
| Qwen 7B | 0.283 | 0.261 | 0.335 | 0.384 | 0.491 | 0.323 | 0.373 |
| DeepSeek 1.3B | 0.232 | 0.262 | 0.294 | 0.302 | 0.323 | 0.352 | 0.313 |
| DeepSeek 6.7B | 0.261 | 0.237 | 0.299 | 0.332 | 0.373 | 0.313 | 0.408 |

Correct programs only (problems where the source has at least 5 correct programs; people on the same problems):

| Source | Problems | Two of its own correct programs | minus two people | A correct program and a person's | minus two people | Two of its wrong programs | minus two people |
|---|---|---|---|---|---|---|---|
| Qwen 0.5B | 66 | 0.577 [0.515, 0.637] | +0.139 [+0.082, +0.199] | 0.382 [0.334, 0.433] | -0.056 [-0.091, -0.022] | 0.256 [0.243, 0.271] | -0.091 [-0.107, -0.075] |
| Qwen 1.5B | 155 | 0.510 [0.475, 0.546] | +0.125 [+0.093, +0.157] | 0.328 [0.299, 0.359] | -0.057 [-0.079, -0.036] | 0.303 [0.286, 0.320] | -0.044 [-0.060, -0.028] |
| Qwen 3B | 181 | 0.549 [0.515, 0.583] | +0.172 [+0.139, +0.205] | 0.324 [0.297, 0.353] | -0.052 [-0.074, -0.033] | 0.345 [0.326, 0.365] | +0.000 [-0.019, +0.020] |
| Qwen 7B | 239 | 0.594 [0.567, 0.623] | +0.234 [+0.207, +0.263] | 0.322 [0.298, 0.345] | -0.038 [-0.055, -0.022] | 0.457 [0.434, 0.480] | +0.121 [+0.099, +0.143] |
| DeepSeek 1.3B | 142 | 0.560 [0.520, 0.599] | +0.176 [+0.138, +0.214] | 0.342 [0.311, 0.374] | -0.042 [-0.066, -0.021] | 0.336 [0.319, 0.353] | -0.011 [-0.029, +0.006] |
| DeepSeek 6.7B | 206 | 0.562 [0.529, 0.594] | +0.192 [+0.161, +0.223] | 0.333 [0.308, 0.358] | -0.037 [-0.055, -0.019] | 0.365 [0.348, 0.383] | +0.028 [+0.009, +0.047] |
| Two models of different families | 202 | 0.467 [0.437, 0.498] | +0.098 [+0.068, +0.127] | | | | |

Correct programs, the same 63 problems for all six models: people 0.439 [0.399, 0.479]; Qwen 0.5B 0.570 [0.510, 0.630] (+0.131 [+0.074, +0.189]); Qwen 1.5B 0.583 [0.529, 0.635] (+0.143 [+0.091, +0.195]); Qwen 3B 0.631 [0.576, 0.685] (+0.192 [+0.137, +0.246]); Qwen 7B 0.671 [0.622, 0.719] (+0.232 [+0.180, +0.285]); DeepSeek 1.3B 0.604 [0.550, 0.663] (+0.164 [+0.111, +0.217]); DeepSeek 6.7B 0.621 [0.562, 0.679] (+0.182 [+0.117, +0.245]).

Correct programs, the same 122 problems for all five models: people 0.403 [0.375, 0.431]; Qwen 1.5B 0.544 [0.507, 0.583] (+0.141 [+0.107, +0.177]); Qwen 3B 0.584 [0.544, 0.625] (+0.182 [+0.145, +0.218]); Qwen 7B 0.648 [0.614, 0.684] (+0.246 [+0.211, +0.282]); DeepSeek 1.3B 0.567 [0.525, 0.608] (+0.164 [+0.127, +0.202]); DeepSeek 6.7B 0.589 [0.547, 0.629] (+0.186 [+0.145, +0.226]).

Bigger minus smaller model of the same family, paired by problem: Qwen 1.5B minus Qwen 0.5B: all programs +0.058 [+0.045, +0.069], correct programs +0.004 [-0.034, +0.041] (65 problems); Qwen 3B minus Qwen 1.5B: all programs +0.054 [+0.042, +0.067], correct programs +0.037 [+0.009, +0.063] (147 problems); Qwen 7B minus Qwen 3B: all programs +0.116 [+0.100, +0.132], correct programs +0.067 [+0.041, +0.093] (176 problems); Qwen 7B minus Qwen 1.5B: all programs +0.170 [+0.153, +0.188], correct programs +0.116 [+0.085, +0.146] (151 problems); DeepSeek 6.7B minus DeepSeek 1.3B: all programs +0.056 [+0.039, +0.073], correct programs +0.016 [-0.017, +0.051] (137 problems).

Under a ban (programs that obey it, against the people who do not use the feature):

| Source | Problems | Without a ban, all programs | With the ban, all programs | With the ban, obeying programs | minus people who avoid it |
|---|---|---|---|---|---|
| People who avoid the feature | 263 | | | 0.392 [0.368, 0.417] | |
| Qwen 1.5B | 263 | 0.309 [0.288, 0.331] | 0.295 [0.275, 0.316] | 0.351 [0.325, 0.379] | -0.041 [-0.063, -0.019] |
| Qwen 3B | 263 | 0.361 [0.337, 0.386] | 0.338 [0.316, 0.361] | 0.394 [0.366, 0.424] | +0.002 [-0.022, +0.028] |
| Qwen 7B | 263 | 0.481 [0.456, 0.507] | 0.470 [0.441, 0.499] | 0.526 [0.495, 0.557] | +0.134 [+0.108, +0.160] |
| DeepSeek 1.3B | 262 | 0.340 [0.320, 0.361] | 0.329 [0.310, 0.350] | 0.383 [0.356, 0.410] | -0.010 [-0.034, +0.013] |
| DeepSeek 6.7B | 263 | 0.398 [0.374, 0.422] | 0.398 [0.373, 0.421] | 0.443 [0.414, 0.474] | +0.051 [+0.025, +0.077] |
| Two models of different families | 263 | | | 0.362 [0.335, 0.389] | -0.030 [-0.052, -0.008] |

Change of "two of its own programs" from no ban to the ban (all programs): Qwen 1.5B -0.014 [-0.023, -0.004]; Qwen 3B -0.023 [-0.035, -0.010]; Qwen 7B -0.011 [-0.030, +0.009]; DeepSeek 1.3B -0.011 [-0.020, -0.002]; DeepSeek 6.7B -0.000 [-0.019, +0.019].

Programs that obey the ban and are correct (at least 5), minus people who avoid the feature: Qwen 1.5B 0.676 [0.608, 0.739] (+0.184 [+0.120, +0.246], 61 problems); Qwen 3B 0.643 [0.590, 0.698] (+0.147 [+0.098, +0.196], 87 problems); Qwen 7B 0.661 [0.617, 0.704] (+0.226 [+0.187, +0.266], 138 problems); DeepSeek 1.3B 0.713 [0.640, 0.782] (+0.191 [+0.119, +0.259], 54 problems); DeepSeek 6.7B 0.635 [0.583, 0.685] (+0.167 [+0.126, +0.212], 109 problems); two models of different families 0.603 [0.552, 0.652] (+0.125 [+0.083, +0.166], 103 problems).

### Chance that two programs have exactly the same approach

| Source | Valid programs | Two of its own programs | minus two people | One of its programs and one person's | minus two people |
|---|---|---|---|---|---|
| People | | 0.205 [0.187, 0.224] | | | |
| Qwen 0.5B | 89.8% | 0.177 [0.160, 0.195] | -0.027 [-0.043, -0.012] | 0.128 [0.112, 0.144] | -0.077 [-0.087, -0.068] |
| Qwen 1.5B | 89.8% | 0.205 [0.183, 0.228] | +0.000 [-0.017, +0.018] | 0.140 [0.123, 0.158] | -0.064 [-0.075, -0.055] |
| Qwen 3B | 95.0% | 0.237 [0.211, 0.263] | +0.032 [+0.012, +0.052] | 0.146 [0.127, 0.165] | -0.059 [-0.070, -0.049] |
| Qwen 7B | 97.4% | 0.338 [0.309, 0.366] | +0.133 [+0.111, +0.156] | 0.169 [0.149, 0.190] | -0.036 [-0.047, -0.026] |
| DeepSeek 1.3B | 94.9% | 0.229 [0.208, 0.251] | +0.024 [+0.005, +0.042] | 0.138 [0.121, 0.156] | -0.067 [-0.078, -0.056] |
| DeepSeek 6.7B | 96.4% | 0.252 [0.227, 0.278] | +0.047 [+0.026, +0.068] | 0.148 [0.130, 0.167] | -0.057 [-0.068, -0.046] |

| Pair | Score | minus two people |
|---|---|---|
| Two people | 0.205 [0.187, 0.224] | |
| Two models of different families (8 pairs) | 0.189 [0.169, 0.210] | -0.016 [-0.031, +0.000] |
| Two models of the same family (7 pairs) | 0.192 [0.172, 0.213] | -0.012 [-0.028, +0.003] |
| Two different models (15 pairs) | 0.191 [0.171, 0.211] | -0.014 [-0.029, +0.001] |
| Two programs from a pool of the six models | 0.199 [0.179, 0.219] | -0.006 [-0.021, +0.009] |
| A model and a person | 0.145 [0.128, 0.162] | -0.060 [-0.070, -0.051] |

All pairs of sources (mean over problems):

| | People | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|---|
| People | 0.205 | 0.128 | 0.140 | 0.146 | 0.169 | 0.138 | 0.148 |
| Qwen 0.5B | 0.128 | 0.177 | 0.168 | 0.164 | 0.167 | 0.173 | 0.145 |
| Qwen 1.5B | 0.140 | 0.168 | 0.205 | 0.201 | 0.213 | 0.188 | 0.182 |
| Qwen 3B | 0.146 | 0.164 | 0.201 | 0.237 | 0.247 | 0.189 | 0.201 |
| Qwen 7B | 0.169 | 0.167 | 0.213 | 0.247 | 0.338 | 0.204 | 0.232 |
| DeepSeek 1.3B | 0.138 | 0.173 | 0.188 | 0.189 | 0.204 | 0.229 | 0.189 |
| DeepSeek 6.7B | 0.148 | 0.145 | 0.182 | 0.201 | 0.232 | 0.189 | 0.252 |

Correct programs only (problems where the source has at least 5 correct programs; people on the same problems):

| Source | Problems | Two of its own correct programs | minus two people | A correct program and a person's | minus two people | Two of its wrong programs | minus two people |
|---|---|---|---|---|---|---|---|
| Qwen 0.5B | 66 | 0.509 [0.438, 0.579] | +0.139 [+0.077, +0.202] | 0.328 [0.274, 0.384] | -0.042 [-0.074, -0.012] | 0.171 [0.155, 0.187] | -0.034 [-0.050, -0.019] |
| Qwen 1.5B | 155 | 0.381 [0.340, 0.424] | +0.105 [+0.071, +0.140] | 0.235 [0.203, 0.270] | -0.041 [-0.058, -0.023] | 0.188 [0.169, 0.209] | -0.017 [-0.033, -0.000] |
| Qwen 3B | 181 | 0.411 [0.369, 0.455] | +0.152 [+0.115, +0.188] | 0.224 [0.194, 0.257] | -0.035 [-0.053, -0.018] | 0.202 [0.180, 0.227] | +0.003 [-0.016, +0.023] |
| Qwen 7B | 239 | 0.434 [0.397, 0.473] | +0.205 [+0.175, +0.238] | 0.203 [0.177, 0.230] | -0.026 [-0.040, -0.012] | 0.293 [0.266, 0.323] | +0.107 [+0.084, +0.130] |
| DeepSeek 1.3B | 142 | 0.461 [0.413, 0.509] | +0.181 [+0.137, +0.228] | 0.256 [0.219, 0.294] | -0.024 [-0.045, -0.003] | 0.212 [0.193, 0.231] | +0.007 [-0.012, +0.024] |
| DeepSeek 6.7B | 206 | 0.419 [0.380, 0.459] | +0.176 [+0.141, +0.212] | 0.214 [0.186, 0.243] | -0.029 [-0.045, -0.013] | 0.198 [0.178, 0.220] | +0.010 [-0.010, +0.030] |
| Two models of different families | 202 | 0.330 [0.295, 0.367] | +0.082 [+0.051, +0.114] | | | | |

Correct programs, the same 63 problems for all six models: people 0.370 [0.320, 0.420]; Qwen 0.5B 0.500 [0.429, 0.572] (+0.130 [+0.069, +0.192]); Qwen 1.5B 0.507 [0.442, 0.570] (+0.136 [+0.076, +0.195]); Qwen 3B 0.562 [0.494, 0.628] (+0.191 [+0.130, +0.254]); Qwen 7B 0.602 [0.540, 0.662] (+0.232 [+0.172, +0.292]); DeepSeek 1.3B 0.532 [0.463, 0.602] (+0.161 [+0.101, +0.220]); DeepSeek 6.7B 0.532 [0.463, 0.603] (+0.161 [+0.092, +0.232]).

Correct programs, the same 122 problems for all five models: people 0.303 [0.266, 0.339]; Qwen 1.5B 0.421 [0.374, 0.471] (+0.118 [+0.077, +0.160]); Qwen 3B 0.469 [0.419, 0.520] (+0.166 [+0.125, +0.210]); Qwen 7B 0.533 [0.487, 0.581] (+0.231 [+0.190, +0.273]); DeepSeek 1.3B 0.467 [0.417, 0.519] (+0.164 [+0.120, +0.210]); DeepSeek 6.7B 0.471 [0.420, 0.522] (+0.169 [+0.122, +0.216]).

Bigger minus smaller model of the same family, paired by problem: Qwen 1.5B minus Qwen 0.5B: all programs +0.028 [+0.015, +0.040], correct programs -0.002 [-0.046, +0.041] (65 problems); Qwen 3B minus Qwen 1.5B: all programs +0.032 [+0.019, +0.045], correct programs +0.043 [+0.014, +0.072] (147 problems); Qwen 7B minus Qwen 3B: all programs +0.101 [+0.084, +0.118], correct programs +0.066 [+0.035, +0.096] (176 problems); Qwen 7B minus Qwen 1.5B: all programs +0.133 [+0.114, +0.152], correct programs +0.118 [+0.084, +0.150] (151 problems); DeepSeek 6.7B minus DeepSeek 1.3B: all programs +0.023 [+0.005, +0.041], correct programs -0.007 [-0.044, +0.033] (137 problems).

Under a ban (programs that obey it, against the people who do not use the feature):

| Source | Problems | Without a ban, all programs | With the ban, all programs | With the ban, obeying programs | minus people who avoid it |
|---|---|---|---|---|---|
| People who avoid the feature | 263 | | | 0.276 [0.245, 0.306] | |
| Qwen 1.5B | 263 | 0.184 [0.159, 0.209] | 0.189 [0.166, 0.214] | 0.270 [0.240, 0.302] | -0.006 [-0.029, +0.018] |
| Qwen 3B | 263 | 0.212 [0.183, 0.242] | 0.205 [0.179, 0.232] | 0.291 [0.258, 0.326] | +0.016 [-0.011, +0.041] |
| Qwen 7B | 263 | 0.309 [0.277, 0.342] | 0.345 [0.311, 0.380] | 0.424 [0.386, 0.462] | +0.148 [+0.120, +0.177] |
| DeepSeek 1.3B | 262 | 0.208 [0.185, 0.233] | 0.207 [0.184, 0.232] | 0.290 [0.260, 0.321] | +0.014 [-0.012, +0.039] |
| DeepSeek 6.7B | 263 | 0.225 [0.198, 0.253] | 0.263 [0.233, 0.293] | 0.339 [0.304, 0.376] | +0.064 [+0.036, +0.092] |
| Two models of different families | 263 | | | 0.278 [0.247, 0.310] | +0.002 [-0.021, +0.025] |

Change of "two of its own programs" from no ban to the ban (all programs): Qwen 1.5B +0.005 [-0.003, +0.014]; Qwen 3B -0.007 [-0.020, +0.006]; Qwen 7B +0.036 [+0.018, +0.055]; DeepSeek 1.3B -0.001 [-0.010, +0.008]; DeepSeek 6.7B +0.037 [+0.020, +0.056].

Programs that obey the ban and are correct (at least 5), minus people who avoid the feature: Qwen 1.5B 0.597 [0.516, 0.673] (+0.184 [+0.114, +0.252], 61 problems); Qwen 3B 0.558 [0.495, 0.623] (+0.158 [+0.107, +0.209], 87 problems); Qwen 7B 0.559 [0.502, 0.614] (+0.225 [+0.179, +0.272], 138 problems); DeepSeek 1.3B 0.651 [0.564, 0.734] (+0.214 [+0.133, +0.292], 54 problems); DeepSeek 6.7B 0.560 [0.499, 0.620] (+0.186 [+0.138, +0.236], 109 problems); two models of different families 0.522 [0.461, 0.583] (+0.136 [+0.088, +0.185], 103 problems).

## Check: bare imports left out (a module counts only when it is called)

### How alike two programs are (Jaccard similarity of the approach sets)

| Source | Valid programs | Two of its own programs | minus two people | One of its programs and one person's | minus two people |
|---|---|---|---|---|---|
| People | | 0.397 [0.386, 0.408] | | | |
| Qwen 0.5B | 89.8% | 0.308 [0.297, 0.320] | -0.089 [-0.103, -0.075] | 0.253 [0.243, 0.262] | -0.144 [-0.154, -0.135] |
| Qwen 1.5B | 89.8% | 0.357 [0.343, 0.371] | -0.040 [-0.055, -0.025] | 0.280 [0.268, 0.290] | -0.118 [-0.128, -0.108] |
| Qwen 3B | 95.0% | 0.415 [0.398, 0.432] | +0.018 [-0.000, +0.037] | 0.300 [0.287, 0.312] | -0.098 [-0.108, -0.087] |
| Qwen 7B | 97.4% | 0.520 [0.502, 0.536] | +0.123 [+0.105, +0.140] | 0.325 [0.312, 0.338] | -0.072 [-0.084, -0.062] |
| DeepSeek 1.3B | 94.9% | 0.380 [0.365, 0.395] | -0.017 [-0.032, -0.002] | 0.282 [0.270, 0.293] | -0.115 [-0.125, -0.106] |
| DeepSeek 6.7B | 96.4% | 0.438 [0.420, 0.456] | +0.041 [+0.024, +0.058] | 0.314 [0.301, 0.327] | -0.083 [-0.093, -0.073] |

| Pair | Score | minus two people |
|---|---|---|
| Two people | 0.397 [0.386, 0.408] | |
| Two models of different families (8 pairs) | 0.340 [0.326, 0.354] | -0.058 [-0.072, -0.043] |
| Two models of the same family (7 pairs) | 0.340 [0.327, 0.354] | -0.057 [-0.071, -0.042] |
| Two different models (15 pairs) | 0.340 [0.327, 0.353] | -0.057 [-0.071, -0.043] |
| Two programs from a pool of the six models | 0.351 [0.337, 0.364] | -0.047 [-0.061, -0.032] |
| A model and a person | 0.292 [0.281, 0.303] | -0.105 [-0.114, -0.096] |

All pairs of sources (mean over problems):

| | People | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|---|
| People | 0.397 | 0.253 | 0.280 | 0.300 | 0.325 | 0.282 | 0.314 |
| Qwen 0.5B | 0.253 | 0.308 | 0.298 | 0.300 | 0.301 | 0.306 | 0.286 |
| Qwen 1.5B | 0.280 | 0.298 | 0.357 | 0.357 | 0.364 | 0.331 | 0.339 |
| Qwen 3B | 0.300 | 0.300 | 0.357 | 0.415 | 0.416 | 0.338 | 0.371 |
| Qwen 7B | 0.325 | 0.301 | 0.364 | 0.416 | 0.520 | 0.348 | 0.398 |
| DeepSeek 1.3B | 0.282 | 0.306 | 0.331 | 0.338 | 0.348 | 0.380 | 0.347 |
| DeepSeek 6.7B | 0.314 | 0.286 | 0.339 | 0.371 | 0.398 | 0.347 | 0.438 |

Correct programs only (problems where the source has at least 5 correct programs; people on the same problems):

| Source | Problems | Two of its own correct programs | minus two people | A correct program and a person's | minus two people | Two of its wrong programs | minus two people |
|---|---|---|---|---|---|---|---|
| Qwen 0.5B | 66 | 0.583 [0.523, 0.642] | +0.193 [+0.136, +0.250] | 0.339 [0.301, 0.379] | -0.050 [-0.082, -0.020] | 0.301 [0.291, 0.312] | -0.096 [-0.109, -0.083] |
| Qwen 1.5B | 155 | 0.535 [0.502, 0.569] | +0.143 [+0.113, +0.174] | 0.339 [0.315, 0.363] | -0.053 [-0.072, -0.035] | 0.336 [0.324, 0.348] | -0.061 [-0.075, -0.047] |
| Qwen 3B | 181 | 0.576 [0.547, 0.605] | +0.178 [+0.149, +0.206] | 0.350 [0.328, 0.372] | -0.048 [-0.066, -0.032] | 0.382 [0.367, 0.396] | -0.015 [-0.031, +0.001] |
| Qwen 7B | 239 | 0.607 [0.583, 0.630] | +0.209 [+0.187, +0.231] | 0.350 [0.331, 0.368] | -0.048 [-0.062, -0.035] | 0.491 [0.474, 0.508] | +0.095 [+0.077, +0.113] |
| DeepSeek 1.3B | 142 | 0.538 [0.501, 0.574] | +0.148 [+0.115, +0.181] | 0.344 [0.320, 0.370] | -0.046 [-0.065, -0.027] | 0.366 [0.353, 0.379] | -0.031 [-0.045, -0.017] |
| DeepSeek 6.7B | 206 | 0.566 [0.538, 0.594] | +0.169 [+0.145, +0.192] | 0.363 [0.342, 0.384] | -0.035 [-0.049, -0.021] | 0.399 [0.385, 0.414] | +0.004 [-0.011, +0.019] |
| Two models of different families | 202 | 0.476 [0.450, 0.503] | +0.080 [+0.056, +0.105] | | | | |

Correct programs, the same 63 problems for all six models: people 0.397 [0.369, 0.425]; Qwen 0.5B 0.585 [0.526, 0.644] (+0.188 [+0.133, +0.246]); Qwen 1.5B 0.569 [0.516, 0.620] (+0.173 [+0.123, +0.222]); Qwen 3B 0.614 [0.564, 0.665] (+0.218 [+0.167, +0.270]); Qwen 7B 0.645 [0.595, 0.695] (+0.249 [+0.203, +0.294]); DeepSeek 1.3B 0.572 [0.517, 0.629] (+0.175 [+0.127, +0.225]); DeepSeek 6.7B 0.585 [0.531, 0.640] (+0.189 [+0.139, +0.237]).

Correct programs, the same 122 problems for all five models: people 0.397 [0.376, 0.418]; Qwen 1.5B 0.555 [0.520, 0.592] (+0.158 [+0.126, +0.194]); Qwen 3B 0.589 [0.554, 0.625] (+0.192 [+0.158, +0.228]); Qwen 7B 0.633 [0.600, 0.667] (+0.236 [+0.207, +0.269]); DeepSeek 1.3B 0.547 [0.508, 0.587] (+0.150 [+0.117, +0.186]); DeepSeek 6.7B 0.575 [0.538, 0.612] (+0.177 [+0.147, +0.210]).

Bigger minus smaller model of the same family, paired by problem: Qwen 1.5B minus Qwen 0.5B: all programs +0.049 [+0.039, +0.058], correct programs -0.019 [-0.053, +0.013] (65 problems); Qwen 3B minus Qwen 1.5B: all programs +0.058 [+0.047, +0.069], correct programs +0.032 [+0.009, +0.055] (147 problems); Qwen 7B minus Qwen 3B: all programs +0.105 [+0.092, +0.117], correct programs +0.046 [+0.024, +0.067] (176 problems); Qwen 7B minus Qwen 1.5B: all programs +0.163 [+0.149, +0.177], correct programs +0.082 [+0.055, +0.107] (151 problems); DeepSeek 6.7B minus DeepSeek 1.3B: all programs +0.058 [+0.044, +0.072], correct programs +0.026 [-0.004, +0.057] (137 problems).

Under a ban (programs that obey it, against the people who do not use the feature):

| Source | Problems | Without a ban, all programs | With the ban, all programs | With the ban, obeying programs | minus people who avoid it |
|---|---|---|---|---|---|
| People who avoid the feature | 263 | | | 0.440 [0.425, 0.455] | |
| Qwen 1.5B | 263 | 0.358 [0.343, 0.374] | 0.348 [0.334, 0.364] | 0.376 [0.359, 0.393] | -0.064 [-0.083, -0.045] |
| Qwen 3B | 263 | 0.414 [0.395, 0.435] | 0.405 [0.389, 0.422] | 0.438 [0.418, 0.459] | -0.001 [-0.023, +0.020] |
| Qwen 7B | 263 | 0.520 [0.501, 0.541] | 0.510 [0.489, 0.532] | 0.537 [0.515, 0.560] | +0.097 [+0.075, +0.119] |
| DeepSeek 1.3B | 262 | 0.378 [0.362, 0.395] | 0.369 [0.354, 0.385] | 0.398 [0.380, 0.417] | -0.041 [-0.061, -0.021] |
| DeepSeek 6.7B | 263 | 0.428 [0.409, 0.448] | 0.433 [0.415, 0.451] | 0.450 [0.430, 0.470] | +0.010 [-0.010, +0.030] |
| Two models of different families | 263 | | | 0.378 [0.361, 0.395] | -0.062 [-0.080, -0.043] |

Change of "two of its own programs" from no ban to the ban (all programs): Qwen 1.5B -0.009 [-0.017, -0.002]; Qwen 3B -0.009 [-0.021, +0.002]; Qwen 7B -0.010 [-0.024, +0.005]; DeepSeek 1.3B -0.009 [-0.017, -0.002]; DeepSeek 6.7B +0.005 [-0.009, +0.018].

Programs that obey the ban and are correct (at least 5), minus people who avoid the feature: Qwen 1.5B 0.623 [0.565, 0.678] (+0.162 [+0.102, +0.218], 61 problems); Qwen 3B 0.628 [0.587, 0.669] (+0.163 [+0.116, +0.209], 87 problems); Qwen 7B 0.654 [0.625, 0.686] (+0.196 [+0.163, +0.229], 138 problems); DeepSeek 1.3B 0.677 [0.614, 0.738] (+0.192 [+0.125, +0.253], 54 problems); DeepSeek 6.7B 0.588 [0.552, 0.624] (+0.121 [+0.087, +0.157], 109 problems); two models of different families 0.554 [0.518, 0.589] (+0.081 [+0.044, +0.117], 103 problems).

### Chance that two programs have exactly the same approach

| Source | Valid programs | Two of its own programs | minus two people | One of its programs and one person's | minus two people |
|---|---|---|---|---|---|
| People | | 0.106 [0.095, 0.117] | | | |
| Qwen 0.5B | 89.8% | 0.079 [0.067, 0.093] | -0.027 [-0.037, -0.016] | 0.045 [0.037, 0.053] | -0.061 [-0.068, -0.054] |
| Qwen 1.5B | 89.8% | 0.109 [0.093, 0.126] | +0.003 [-0.009, +0.015] | 0.059 [0.049, 0.069] | -0.047 [-0.054, -0.041] |
| Qwen 3B | 95.0% | 0.148 [0.128, 0.169] | +0.042 [+0.025, +0.059] | 0.066 [0.056, 0.077] | -0.040 [-0.047, -0.033] |
| Qwen 7B | 97.4% | 0.212 [0.188, 0.236] | +0.106 [+0.088, +0.124] | 0.073 [0.061, 0.086] | -0.033 [-0.041, -0.026] |
| DeepSeek 1.3B | 94.9% | 0.115 [0.098, 0.133] | +0.009 [-0.005, +0.023] | 0.055 [0.045, 0.065] | -0.051 [-0.059, -0.044] |
| DeepSeek 6.7B | 96.4% | 0.158 [0.137, 0.179] | +0.051 [+0.035, +0.069] | 0.069 [0.058, 0.082] | -0.037 [-0.044, -0.029] |

| Pair | Score | minus two people |
|---|---|---|
| Two people | 0.106 [0.095, 0.117] | |
| Two models of different families (8 pairs) | 0.092 [0.077, 0.108] | -0.014 [-0.025, -0.003] |
| Two models of the same family (7 pairs) | 0.094 [0.080, 0.109] | -0.012 [-0.023, -0.001] |
| Two different models (15 pairs) | 0.093 [0.079, 0.109] | -0.013 [-0.024, -0.002] |
| Two programs from a pool of the six models | 0.100 [0.086, 0.116] | -0.006 [-0.017, +0.005] |
| A model and a person | 0.061 [0.051, 0.072] | -0.045 [-0.051, -0.039] |

All pairs of sources (mean over problems):

| | People | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|---|
| People | 0.106 | 0.045 | 0.059 | 0.066 | 0.073 | 0.055 | 0.069 |
| Qwen 0.5B | 0.045 | 0.079 | 0.074 | 0.075 | 0.067 | 0.075 | 0.063 |
| Qwen 1.5B | 0.059 | 0.074 | 0.109 | 0.108 | 0.103 | 0.089 | 0.094 |
| Qwen 3B | 0.066 | 0.075 | 0.108 | 0.148 | 0.137 | 0.093 | 0.113 |
| Qwen 7B | 0.073 | 0.067 | 0.103 | 0.137 | 0.212 | 0.089 | 0.121 |
| DeepSeek 1.3B | 0.055 | 0.075 | 0.089 | 0.093 | 0.089 | 0.115 | 0.090 |
| DeepSeek 6.7B | 0.069 | 0.063 | 0.094 | 0.113 | 0.121 | 0.090 | 0.158 |

Correct programs only (problems where the source has at least 5 correct programs; people on the same problems):

| Source | Problems | Two of its own correct programs | minus two people | A correct program and a person's | minus two people | Two of its wrong programs | minus two people |
|---|---|---|---|---|---|---|---|
| Qwen 0.5B | 66 | 0.408 [0.338, 0.476] | +0.204 [+0.139, +0.271] | 0.174 [0.138, 0.211] | -0.030 [-0.056, -0.005] | 0.072 [0.062, 0.084] | -0.034 [-0.044, -0.024] |
| Qwen 1.5B | 155 | 0.288 [0.251, 0.326] | +0.139 [+0.108, +0.171] | 0.125 [0.103, 0.148] | -0.024 [-0.037, -0.012] | 0.088 [0.076, 0.102] | -0.018 [-0.028, -0.007] |
| Qwen 3B | 181 | 0.306 [0.269, 0.343] | +0.166 [+0.135, +0.198] | 0.119 [0.098, 0.140] | -0.021 [-0.033, -0.009] | 0.111 [0.095, 0.127] | +0.009 [-0.005, +0.023] |
| Qwen 7B | 239 | 0.301 [0.269, 0.336] | +0.179 [+0.154, +0.206] | 0.096 [0.080, 0.114] | -0.026 [-0.036, -0.016] | 0.165 [0.145, 0.187] | +0.074 [+0.058, +0.092] |
| DeepSeek 1.3B | 142 | 0.317 [0.273, 0.361] | +0.163 [+0.125, +0.201] | 0.134 [0.109, 0.160] | -0.019 [-0.034, -0.005] | 0.097 [0.084, 0.112] | -0.009 [-0.020, +0.003] |
| DeepSeek 6.7B | 206 | 0.303 [0.267, 0.338] | +0.172 [+0.143, +0.202] | 0.117 [0.098, 0.137] | -0.014 [-0.024, -0.003] | 0.105 [0.090, 0.120] | +0.011 [-0.003, +0.026] |
| Two models of different families | 202 | 0.207 [0.179, 0.238] | +0.075 [+0.052, +0.099] | | | | |

Correct programs, the same 63 problems for all six models: people 0.209 [0.178, 0.243]; Qwen 0.5B 0.409 [0.340, 0.478] (+0.200 [+0.135, +0.266]); Qwen 1.5B 0.391 [0.327, 0.454] (+0.182 [+0.128, +0.239]); Qwen 3B 0.436 [0.372, 0.500] (+0.227 [+0.171, +0.285]); Qwen 7B 0.468 [0.403, 0.536] (+0.259 [+0.204, +0.316]); DeepSeek 1.3B 0.402 [0.333, 0.475] (+0.193 [+0.134, +0.255]); DeepSeek 6.7B 0.405 [0.338, 0.473] (+0.196 [+0.140, +0.255]).

Correct programs, the same 122 problems for all five models: people 0.167 [0.145, 0.191]; Qwen 1.5B 0.321 [0.278, 0.366] (+0.154 [+0.117, +0.192]); Qwen 3B 0.361 [0.316, 0.409] (+0.194 [+0.156, +0.232]); Qwen 7B 0.403 [0.356, 0.451] (+0.235 [+0.197, +0.275]); DeepSeek 1.3B 0.329 [0.281, 0.380] (+0.162 [+0.123, +0.202]); DeepSeek 6.7B 0.355 [0.309, 0.402] (+0.188 [+0.149, +0.227]).

Bigger minus smaller model of the same family, paired by problem: Qwen 1.5B minus Qwen 0.5B: all programs +0.030 [+0.021, +0.039], correct programs -0.022 [-0.066, +0.020] (65 problems); Qwen 3B minus Qwen 1.5B: all programs +0.039 [+0.028, +0.051], correct programs +0.036 [+0.009, +0.062] (147 problems); Qwen 7B minus Qwen 3B: all programs +0.064 [+0.051, +0.076], correct programs +0.037 [+0.011, +0.063] (176 problems); Qwen 7B minus Qwen 1.5B: all programs +0.103 [+0.087, +0.119], correct programs +0.074 [+0.045, +0.103] (151 problems); DeepSeek 6.7B minus DeepSeek 1.3B: all programs +0.043 [+0.028, +0.057], correct programs +0.021 [-0.013, +0.057] (137 problems).

Under a ban (programs that obey it, against the people who do not use the feature):

| Source | Problems | Without a ban, all programs | With the ban, all programs | With the ban, obeying programs | minus people who avoid it |
|---|---|---|---|---|---|
| People who avoid the feature | 263 | | | 0.150 [0.131, 0.171] | |
| Qwen 1.5B | 263 | 0.104 [0.085, 0.123] | 0.097 [0.080, 0.115] | 0.128 [0.108, 0.150] | -0.022 [-0.040, -0.003] |
| Qwen 3B | 263 | 0.142 [0.117, 0.167] | 0.117 [0.097, 0.138] | 0.157 [0.132, 0.183] | +0.007 [-0.015, +0.028] |
| Qwen 7B | 263 | 0.205 [0.177, 0.233] | 0.206 [0.178, 0.236] | 0.241 [0.212, 0.273] | +0.091 [+0.068, +0.116] |
| DeepSeek 1.3B | 262 | 0.108 [0.089, 0.128] | 0.099 [0.082, 0.117] | 0.137 [0.115, 0.161] | -0.013 [-0.034, +0.006] |
| DeepSeek 6.7B | 263 | 0.144 [0.120, 0.168] | 0.142 [0.120, 0.164] | 0.170 [0.146, 0.197] | +0.020 [-0.001, +0.042] |
| Two models of different families | 263 | | | 0.119 [0.100, 0.140] | -0.031 [-0.048, -0.014] |

Change of "two of its own programs" from no ban to the ban (all programs): Qwen 1.5B -0.007 [-0.014, +0.000]; Qwen 3B -0.025 [-0.036, -0.014]; Qwen 7B +0.001 [-0.014, +0.016]; DeepSeek 1.3B -0.009 [-0.015, -0.003]; DeepSeek 6.7B -0.002 [-0.016, +0.011].

Programs that obey the ban and are correct (at least 5), minus people who avoid the feature: Qwen 1.5B 0.424 [0.349, 0.496] (+0.188 [+0.118, +0.258], 61 problems); Qwen 3B 0.389 [0.334, 0.448] (+0.157 [+0.106, +0.209], 87 problems); Qwen 7B 0.371 [0.324, 0.421] (+0.184 [+0.145, +0.225], 138 problems); DeepSeek 1.3B 0.485 [0.398, 0.570] (+0.220 [+0.141, +0.295], 54 problems); DeepSeek 6.7B 0.359 [0.308, 0.409] (+0.143 [+0.100, +0.189], 109 problems); two models of different families 0.296 [0.249, 0.344] (+0.074 [+0.034, +0.115], 103 problems).

## Is a majority choice of people amplified?

Every (problem, feature) pair, grouped by the share of human solutions that use the feature. Cells: mean share of the source's programs that use it.

| Share among people | Pairs | People | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|---|---|
| 0 (no person uses it) | 18749 | 0.000 | 0.007 | 0.006 | 0.005 | 0.003 | 0.004 | 0.004 |
| 0.0 to 0.1 | 23296 | 0.015 | 0.018 | 0.017 | 0.017 | 0.015 | 0.016 | 0.017 |
| 0.1 to 0.2 | 1126 | 0.142 | 0.113 | 0.135 | 0.147 | 0.155 | 0.126 | 0.143 |
| 0.2 to 0.3 | 527 | 0.247 | 0.159 | 0.194 | 0.213 | 0.237 | 0.194 | 0.233 |
| 0.3 to 0.4 | 383 | 0.346 | 0.179 | 0.227 | 0.258 | 0.279 | 0.209 | 0.261 |
| 0.4 to 0.5 | 287 | 0.447 | 0.243 | 0.296 | 0.332 | 0.357 | 0.282 | 0.368 |
| 0.5 to 0.6 | 188 | 0.548 | 0.247 | 0.327 | 0.392 | 0.450 | 0.337 | 0.455 |
| 0.6 to 0.7 | 185 | 0.645 | 0.327 | 0.411 | 0.449 | 0.505 | 0.410 | 0.528 |
| 0.7 to 0.8 | 157 | 0.748 | 0.398 | 0.421 | 0.469 | 0.510 | 0.442 | 0.521 |
| 0.8 to 0.9 | 148 | 0.852 | 0.478 | 0.524 | 0.552 | 0.610 | 0.528 | 0.603 |
| 0.9 to 1.0 | 365 | 0.967 | 0.691 | 0.746 | 0.790 | 0.831 | 0.763 | 0.811 |

The same for correct programs only (problems with at least 5); each cell is people -> model on the model's own problems.

| Share among people | Qwen 0.5B | Qwen 1.5B | Qwen 3B | Qwen 7B | DeepSeek 1.3B | DeepSeek 6.7B |
|---|---|---|---|---|---|---|
| 0 (no person uses it) | 0.000 -> 0.004 | 0.000 -> 0.003 | 0.000 -> 0.003 | 0.000 -> 0.003 | 0.000 -> 0.002 | 0.000 -> 0.002 |
| 0.0 to 0.1 | 0.013 -> 0.009 | 0.014 -> 0.011 | 0.014 -> 0.013 | 0.015 -> 0.014 | 0.014 -> 0.010 | 0.014 -> 0.011 |
| 0.1 to 0.2 | 0.147 -> 0.100 | 0.142 -> 0.132 | 0.142 -> 0.146 | 0.143 -> 0.157 | 0.143 -> 0.120 | 0.142 -> 0.143 |
| 0.2 to 0.3 | 0.247 -> 0.248 | 0.248 -> 0.235 | 0.248 -> 0.254 | 0.247 -> 0.273 | 0.247 -> 0.225 | 0.247 -> 0.254 |
| 0.3 to 0.4 | 0.344 -> 0.262 | 0.345 -> 0.255 | 0.345 -> 0.288 | 0.346 -> 0.304 | 0.344 -> 0.235 | 0.347 -> 0.320 |
| 0.4 to 0.5 | 0.449 -> 0.491 | 0.449 -> 0.445 | 0.449 -> 0.424 | 0.448 -> 0.412 | 0.449 -> 0.385 | 0.448 -> 0.473 |
| 0.5 to 0.6 | 0.548 -> 0.310 | 0.548 -> 0.383 | 0.550 -> 0.433 | 0.550 -> 0.472 | 0.549 -> 0.435 | 0.549 -> 0.506 |
| 0.6 to 0.7 | 0.644 -> 0.440 | 0.644 -> 0.502 | 0.644 -> 0.512 | 0.642 -> 0.534 | 0.643 -> 0.489 | 0.644 -> 0.612 |
| 0.7 to 0.8 | 0.747 -> 0.523 | 0.747 -> 0.629 | 0.744 -> 0.595 | 0.745 -> 0.616 | 0.747 -> 0.592 | 0.746 -> 0.640 |
| 0.8 to 0.9 | 0.856 -> 0.683 | 0.852 -> 0.613 | 0.855 -> 0.656 | 0.851 -> 0.684 | 0.850 -> 0.563 | 0.857 -> 0.649 |
| 0.9 to 1.0 | 0.965 -> 0.868 | 0.965 -> 0.800 | 0.964 -> 0.834 | 0.968 -> 0.856 | 0.966 -> 0.845 | 0.966 -> 0.862 |

Features that 20% to 80% of the people use (1727 problem-feature pairs). "Decided" is |share - 0.5| x 2: 0 when half the programs use the feature, 1 when all or none do.

| Source | Decided | minus people | Share of these features used by under 10% or over 90% of its programs |
|---|---|---|---|
| People | 0.322 [0.313, 0.332] | | 0 by definition |
| Qwen 0.5B | 0.603 [0.582, 0.623] | +0.281 [+0.258, +0.303] | 41.6% |
| Qwen 1.5B | 0.571 [0.550, 0.592] | +0.248 [+0.226, +0.271] | 34.5% |
| Qwen 3B | 0.582 [0.561, 0.604] | +0.260 [+0.236, +0.282] | 33.8% |
| Qwen 7B | 0.644 [0.623, 0.666] | +0.321 [+0.297, +0.346] | 43.0% |
| DeepSeek 1.3B | 0.584 [0.562, 0.607] | +0.262 [+0.238, +0.286] | 38.3% |
| DeepSeek 6.7B | 0.588 [0.566, 0.612] | +0.266 [+0.240, +0.292] | 35.3% |

## The banned feature (263 problems)

| Source | Uses it, no ban | Uses it, with the ban |
|---|---|---|
| People | 0.542 [0.524, 0.559] | |
| Qwen 0.5B | 0.242 [0.216, 0.269] |  |
| Qwen 1.5B | 0.323 [0.292, 0.355] | 0.276 [0.250, 0.305] |
| Qwen 3B | 0.381 [0.347, 0.415] | 0.307 [0.277, 0.338] |
| Qwen 7B | 0.440 [0.400, 0.483] | 0.235 [0.205, 0.268] |
| DeepSeek 1.3B | 0.313 [0.281, 0.346] | 0.280 [0.250, 0.310] |
| DeepSeek 6.7B | 0.432 [0.395, 0.470] | 0.260 [0.227, 0.294] |
