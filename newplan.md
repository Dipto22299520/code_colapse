# Plan v2: Narrow Models Are Brittle

**Working title:** Narrow but Confident: Solution Diversity, Not Accuracy, Predicts Whether Code Models Survive Constraints

**Target:** ARR, 4 January 2027 (ACL 2027). If the full version is not ready, hold for the next ARR cycle. Do not submit a thin version.
**Track:** Special theme (Homogenization and knowledge collapse in LLMs) if piece 3 works. Otherwise NLP and Code Models.
**People:**
- Dipto (lead): design, ban benchmark, main analysis, mechanism, writing
- Fabia: harness, sampling, all tuning runs, weight interpolation
- Sanchary Roy: diversity metric, human baseline, ban compliance checker, hand validation

---

## 1. Why the plan changed

The v1 claim was "tuning narrows code models and calibration cannot see it". Three things broke it.

1. **Our first result went the other way.** Human-data SFT made Qwen more diverse, not less.
2. **That result is already published.** Skobelev et al. (arXiv 2609.16454, NeurIPS 2026) fine-tune LLMs on CodeNet and show diversity moves toward the human level. Karouzos et al. (arXiv 2604.16027) show collapse depends on the training data and already separate "errors removed" from "narrowing among correct answers".
3. **The calibration claim is weak.** ECE is 0.62 at both ends, so confidence is near useless. After temperature scaling it moves from 0.163 to 0.262. And nobody expects correctness confidence to track diversity.

What nobody has shown: **that a narrow code model actually fails at something a diverse one can do.** v1 had this as piece 3. In v2 it is the whole paper.

## 2. Claim

> How many distinct ways a code model can solve a problem predicts whether it still succeeds when its favourite way is ruled out. Accuracy (pass@1) and confidence do not predict this. The training data decides how narrow the model is, and the narrowing can be caused, measured and undone.

Three sub-claims, each tied to an experiment:

| # | Sub-claim | Experiment |
|---|---|---|
| C1 | Diversity predicts success under constraints, at matched pass@1 | Pieces 1–3 |
| C2 | The effect is causal: narrow the data, the model becomes brittle; widen it, the model recovers | Pieces 2, 5 |
| C3 | Models stay confident when they are stuck | Piece 4 |

## 3. What we build on, and what is new

| Prior work | What it shows | What we add |
|---|---|---|
| Skobelev et al. 2609.16454 | SFT on human data moves diversity toward human level (incl. CodeNet) | The functional cost of being off-target |
| Karouzos et al. 2604.16027 | Collapse is set by training data composition | A controlled data-diversity manipulation on code, with a downstream outcome |
| Lee et al. 2408.14504; 2503.00691 | Instruct code models are less diverse than base models and humans | Whether that matters for solving tasks |
| DivSFT (NeurIPS 2026) | A training method that raises code diversity | We use it as a baseline and test if its diversity gain buys constraint robustness |
| 2601.22047 (instruction-following interference) | Even self-evident constraints make models fail | We must subtract this effect (see controls in piece 1) |
| CodeIF 2502.19166 | Benchmarks constraint following in code | Our bans are derived from human solution data and tied to diversity |

**Week 1 task (Dipto):** read all six in full. If any of them already links diversity to constrained success, change the claim before spending compute.

## 4. Setup

### Carried over from v1 (done)
- 500 AtCoder tasks from CodeNet, 100–300 human Python solutions each, validated tests, sandboxed judging.
- 256 samples per task at T = 1.0 plus one greedy answer.
- Structural approach clusters and the six diversity metrics.
- Qwen2.5-Coder-1.5B-Instruct: base and 6 human-SFT checkpoints sampled.

### Models
| Role | Models |
|---|---|
| Main (all regimes) | Qwen2.5-Coder-1.5B, DeepSeek-Coder-1.3B |
| Scale trend (no tuning, just evaluate) | Qwen2.5-Coder 0.5B, 3B, 7B; DeepSeek-Coder 6.7B |
| Dropped | Llama-3.2-1B (adds little) |

Every model is evaluated in both its **pretrained** and **instruct** release.
Pretrained models get a completion-style prompt. As a control, the instruct model is also run with that same completion prompt.

### Tuning regimes (main models only)
All SFT regimes use the same size (5,968 examples, 4 per problem), same steps, same hyperparameters. Only the data changes.

| Regime | Data | Expected effect |
|---|---|---|
| H-wide | 4 human solutions from 4 different approach clusters | Widens (done for Qwen as v1 SFT; redo with cluster-aware picking) |
| H-narrow | 4 human solutions from the single largest cluster | Narrows. Same source as H-wide, so it isolates data diversity |
| Self-1, Self-2, Self-3 | The model's own correct samples, retrained for 3 rounds | Narrows more each round. This is the knowledge-collapse loop |
| RL | GRPO with test-pass reward | Narrows. Cut first if time is short |
| DivSFT | As in the DivSFT paper | Widens. External baseline |
| Interp | Weight mix between the narrowest and widest model, α = 0.25, 0.5, 0.75 | Smooth range of diversity at similar pass@1 |

H-wide vs H-narrow is the key pair. Same humans, same problems, same amount of data. If only this pair differs in ban success, C2 holds.

**New data work needed:** validated tests for the ~1,500 training problems (for Self and RL), and cluster labels for training-problem human solutions (for H-wide / H-narrow).

## 5. The six pieces

### Piece 1. The ban benchmark
For each task, forbid one approach in the prompt and ask the model to solve it another way.

- **Shared ban (main).** One fixed ban per task, the same for every model. Picked from human data: the most common human feature (construct, module or call) that at least 20 % of accepted human solutions do not use. This proves the task is solvable without it.
- **Own ban (secondary).** Ban the top feature of the model's own most common correct approach.
- **Success** = passes all tests **and** the banned feature is absent (AST check, reusing the approach extractor).
- Report three outcomes: solved, violated the ban, complied but failed tests.
- 64 samples plus greedy per task per ban.

**Controls (all needed):**
| Control | Why |
|---|---|
| Self-evident constraint: forbid something the model's own solution never uses | Any added constraint hurts (2601.22047). Ban cost = drop beyond this control |
| Neutral extra sentence | Cost of a longer prompt |
| Filtered pass@k: among the existing 256 unconstrained samples, count correct programs that already avoid the feature | Needs no new sampling. Measures whether the other route exists at all, separate from instruction following |
| Prefix start: give the first lines of a human solution from another cluster and let the model finish | Tells "cannot do it" apart from "will not choose it" |

SFT on raw solutions may weaken instruction following. The filtered pass@k and prefix controls protect the result from that.

### Piece 2. Models that differ in diversity
Run every regime in section 4. Report pass@1, pass@k, ECE and the six diversity metrics for each. Deliverable: a table and a figure showing diversity spans a wide range while pass@1 stays in a narrow band.

### Piece 3. Main result: what predicts ban success?
- Unit: one (model condition, task) pair.
- Outcome: ban success rate.
- Predictors: per-task diversity of that model, unconstrained pass rate on that task, greedy confidence.
- Model: mixed-effects logistic regression with random effects for task and model family.
- Diversity is measured on one half of the samples and filtered pass@k on the other half, to avoid circularity. The prompted ban uses fresh samples.
- Headline figure: ban success against diversity, one point per model condition, coloured by pass@1.
- Also report: partial correlation of ban success with diversity given pass@1, and with pass@1 given diversity.

### Piece 4. Calibration under constraint
- Greedy confidence and ECE with and without the ban.
- **Confident-but-stuck rate:** share of ban failures where confidence is in the top quartile.
- Does confidence drop when the favourite route is removed? Does the drop predict failure?
- Report temperature-scaled ECE fitted per model, not one fixed T.
- Second confidence signal: agreement among samples. Note that this signal is itself a diversity measure, so compare it with token confidence.

### Piece 5. Fix
- Weight interpolation from narrow to wide. No retraining.
- DivSFT as the trained fix.
- Success means ban robustness comes back while pass@1 holds.
- Null control: temperature scaling and higher sampling temperature.

### Piece 6. Mechanism
- Token entropy by output position, per regime.
- Find the decision point: the earliest position where the final approach cluster can be predicted from the prefix.
- Causal test: the prefix-start control from piece 1, with the swap placed before and after the decision point.
- Cut this piece first if time runs out (after RL).

## 6. Timeline

| Week | Dates | Work | Who |
|---|---|---|---|
| 1 | 16–22 Nov | Read the six papers. Finish judging the 5 middle Qwen checkpoints. Build ban picker and compliance checker. Run filtered pass@k on existing samples. Run prompted shared ban on Qwen base and final. Mark the 20-task hand check. | Dipto reads and analyses, Sanchary builds checker and marks, Fabia samples |
| | 22 Nov | **Kill check 1** | Dipto |
| 2 | 23–29 Nov | Validate tests on training problems. Build H-wide, H-narrow, Self-1 data. Train them on Qwen. Sample pretrained Qwen and DeepSeek. | Fabia trains, Sanchary data, Dipto controls |
| 3 | 30 Nov–6 Dec | Self-2, Self-3. Same regimes on DeepSeek. Full ban benchmark with all controls on every finished condition. | Fabia, Dipto |
| | 6 Dec | **Kill check 2** | Dipto |
| 4 | 7–13 Dec | Interpolation, DivSFT, RL. Scale models (0.5B to 7B). | Fabia runs, Sanchary judges |
| 5 | 14–20 Dec | Main regression. Calibration under constraint. Mechanism. **Track decision 20 Dec.** | Dipto, Sanchary |
| 6 | 21–27 Dec | Second prompt for robustness. Reruns. Full draft with all figures. | Dipto writes, Fabia and Sanchary figures |
| 7 | 28 Dec–4 Jan | Revise, check every number against `stats.json`, submit | All |

### Rough compute (estimate, from v1 timings)
- About 36 model conditions. Each needs roughly 1 A100 hour (256 unconstrained samples, plus bans and controls) and 1 hour of CPU judging. The 7B models take several times longer.
- About 14 tuning runs on the 1.3–1.5B models.
- This fits on the A100 plus the RTX Pro 6000 inside weeks 2–4 if both run in parallel.

## 7. Decision points

- **Week 1 reading:** if prior work already ties diversity to constrained success, change the claim.
- **22 Nov (kill check 1):** Qwen final is more diverse than Qwen base at similar pass@1. If it does not beat base on shared bans, after subtracting the self-evident control, in either filtered pass@k or the prompted ban, stop. Diversity has no measurable cost in this setting.
- **6 Dec (kill check 2):** H-narrow must be less diverse than H-wide, and worse under bans. If the data manipulation does not move diversity, drop C2 and write the paper as a correlational study (weaker, Findings-level).
- **20 Dec (track decision):** clear diversity effect in the regression across both model families means theme track.
- **28 Dec (submit or hold):** if DeepSeek or the controls are missing, hold for the next ARR cycle.

## 8. What each outcome means

| Result | Paper |
|---|---|
| C1 + C2 + C3 hold on both families | Strong main-conference paper, theme track |
| C1 + C2 hold, confidence does drop under bans | Still strong. Calibration becomes a short section |
| C1 holds only as a correlation | Findings-level |
| C1 fails | No paper. Report as a short negative result or stop |

## 9. Risks

| Risk | Response |
|---|---|
| Any constraint hurts, not just bans | Self-evident and neutral controls; report ban cost as the difference |
| SFT on raw solutions breaks instruction following | Filtered pass@k and prefix start do not depend on following instructions |
| Diversity and filtered pass@k are circular | Split-half samples; prompted ban uses fresh samples |
| Pretrained and instruct models need different prompts | Run instruct with the completion prompt too |
| Only 164 of 500 tasks have 20 correct programs in both checkpoints | Also report at 10 correct programs; report how many tasks each analysis uses; ban analysis uses all tasks solvable unconstrained |
| Clustering is noisy | 20-task hand check in week 1, two markers, report agreement |
| One prompt | Second prompt in week 6 on the main models |
| One language, one benchmark | Stated as a limitation. Stretch goal: CodeNet C++ for the two main models |
| Self-distillation does not narrow in 3 rounds | Add a top-cluster-only variant (keep only the model's most common correct approach) |
| Time | Cut order: RL, piece 6, scale models. Never cut the controls in piece 1 |

## 10. Out of scope

- SQL control on BIRD (v1). The ban design replaces it. The data stays ready if a reviewer asks.
- Bash and Cypher
- Grammar-constrained decoding
- Non-English prompts
- Models above 7B