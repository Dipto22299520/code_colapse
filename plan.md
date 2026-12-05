# Plan: Calibration Is Blind to Collapse in Small Code Models

**Target:** ARR, 4 January 2027 (ACL 2027)
**Track:** Special theme if the cost experiment works. Otherwise NLP and Code Models.
**People:**
- Dipto (lead): design, cost experiment, mechanism, writing
- Fabia: harness, sampling, SFT runs, weight interpolation
- Sanchary Roy: diversity metric, human baseline, SQL control

## Claim

Tuning makes small code models (≤3B) more accurate and better calibrated.
At the same time they cover less of what human programmers write.
Standard metrics (pass@1, ECE) cannot see this.

## Setup

| Item | Choice |
|---|---|
| Models | Qwen2.5-Coder-1.5B, DeepSeek-Coder-1.3B, Llama-3.2-1B (non-code control) |
| Main language | Python, on CodeNet (many accepted human solutions per problem) |
| Control | SQL on BIRD (one right answer, so convergence is harmless) |
| Tuning | SFT only, saved at several checkpoints. RL only if ahead by week 5. |
| Sampling | 256 samples per task, about 500 tasks, vLLM, one fixed prompt |

## The five pieces

### 1. Headline figure
- Across SFT checkpoints, plot pass@1, ECE and solution diversity.
- Expected: pass@1 up, ECE down, diversity down.
- Same plot for all three models.

### 2. Human baseline
- Take accepted human solutions per CodeNet problem.
- Measure how much of the human solution space each checkpoint covers.
- Report rare constructs and APIs separately from common ones.

### 3. Cost experiment (decides the track)
- Find each model's favourite approach per task.
- Ban it in the prompt ("solve without sorting", "do not use pandas").
- Compare success for base vs tuned.
- Strong result: tuned fails where base still finds another route.

### 4. Mechanism
- Token entropy by position in the output.
- Test whether the loss sits in a few early choice tokens (which algorithm, which API).

### 5. Fix
- Interpolate base and tuned weights at several mixing ratios. No retraining.
- Goal: coverage comes back, pass@1 stays.
- Null control: post-hoc temperature scaling (should change nothing under greedy decoding).

## Diversity metric

- Measure diversity among **correct** outputs only, so removing errors is not counted as collapse.
- Do not cluster by execution. Correct solutions all pass the same tests.
- Cluster by structure: normalized AST, constructs used, APIs used.
- Compare model and human distributions with KL or coverage of human clusters.

## Timeline

| Week | Dates | Work | Who |
|---|---|---|---|
| 1 | 10–16 Nov | Read arXiv 2609.16454 and 2604.16027 in full. Build harness and sample base models. Collect CodeNet human solutions. | Dipto reads, Fabia builds, Sanchary collects |
| 2 | 17–23 Nov | SFT runs with checkpoints. Diversity metric code, checked by hand on 20 tasks. | Fabia runs, Sanchary builds metric |
| 3 | 24–30 Nov | Sample all checkpoints. Human baseline. Headline figure. | Fabia samples, Sanchary baseline, Dipto figure |
| | 30 Nov | **Kill check** | Dipto |
| 4 | 1–7 Dec | Cost experiment. SQL control starts. | Dipto, Sanchary |
| 5 | 8–14 Dec | Mechanism analysis. Weight interpolation starts. **Track decision.** | Dipto, Fabia |
| 6 | 15–21 Dec | Finish weight interpolation and SQL control. Buffer for reruns. | Fabia, Sanchary |
| 7 | 22–28 Dec | Full draft. Figures and tables. | Dipto writes, Fabia and Sanchary figures |
| 8 | 29 Dec–4 Jan | Revise, check numbers, submit | All |

## Decision points

- **Week 1:** If 2609.16454 already shows calibration and diversity coming apart at this scale, stop or change the claim.
- **30 Nov (kill check):** No drop in diversity across checkpoints means stop, or write a short negative-result paper.
- **14 Dec (track decision):** Clear gap in the cost experiment means theme track. No gap means NLP and Code Models.

## Risks

| Risk | Response |
|---|---|
| Prior work covers the core claim | Week 1 reading comes before any compute |
| Structural clustering is noisy | Validate on human solutions first, by hand on 20 tasks |
| Zero-shot scores swing with the prompt | Fix one prompt and report it |
| Diversity drop is only error removal | Correct-only diversity, plus SQL control |
| Time | No RL, no Bash, no Cypher. Cut piece 4 before piece 3. |

## Out of scope

- GRPO and other RL tuning
- Bash and Cypher
- Grammar-constrained decoding
- Non-English prompts