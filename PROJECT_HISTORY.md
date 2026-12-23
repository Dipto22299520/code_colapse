# Project history: do narrow code models break when their favourite approach is banned?

Status on 23 December 2026. This file tells the whole story of the paper and the codebase: what we
wanted to show, what we did, what we found, what went wrong and what is still open. It assumes no
earlier knowledge of the project.

**If you are giving a second opinion:** read sections 1, 5 (above all 5.9), 6 and 8, then answer the
questions in section 9. The weak points are listed on purpose. Please attack them.

## Contents

1. [The short version](#1-the-short-version)
2. [Words used in this project](#2-words-used-in-this-project)
3. [What we wanted to do](#3-what-we-wanted-to-do)
4. [What we built and ran](#4-what-we-built-and-ran)
5. [What we found](#5-what-we-found)
6. [Verdict on each claim](#6-verdict-on-each-claim)
7. [What went wrong and how it was handled](#7-what-went-wrong-and-how-it-was-handled)
8. [Weak points and open problems](#8-weak-points-and-open-problems)
9. [Questions for the second opinion](#9-questions-for-the-second-opinion)
10. [What is left before the deadline](#10-what-is-left-before-the-deadline)
11. [Timeline](#11-timeline)
12. [Where everything is](#12-where-everything-is)

---

## 1. The short version

**The idea.** A code model can solve a problem in several ways (sorting, a dictionary, a formula). We
expected a model that knows few ways to fail when its favourite way is forbidden, even if its normal
accuracy looks fine. If true, solution diversity would be a hidden quality that accuracy and
confidence miss.

**The test.** We took 500 AtCoder problems with 100 to 300 human solutions each. We ran 11 versions of
two small code models (Qwen2.5-Coder-1.5B and DeepSeek-Coder-1.3B). Some were fine-tuned on
deliberately varied human solutions, others on deliberately uniform ones. We then forbade a common
approach in the prompt and measured who could still solve the problem.

**The result.**

- We **can** make a model more or less diverse by changing only its training data. The effect is large.
- That **does not detectably change** how well it copes with a ban, in either model family.
- Across all 11 versions, diversity does not significantly predict success under a ban. Ordinary
  accuracy on the same problem predicts it strongly. **This average hides two opposite effects**: diversity
  goes with more success where the model normally relies on the banned feature, and slightly less elsewhere.
  Most of this is explained by what the model already writes without a ban (section 5.9).
- **The ban prompt barely changes what the models write.** Correct, ban-free programs are 5.5% of answers
  without a ban and 5.7% with it.
- Under a ban, success drops by about 40% while the model's confidence hardly moves.

**The consequence.** The paper's main claim is not supported. Our own plan says of this case: *"C1
fails: No paper. Report as a short negative result or stop."* The proposal on the table is to reframe:
**"solution diversity does not buy robustness to constraints."** After an outside review on 23 December, a
second framing looks stronger: **"code models largely ignore 'do not use X', and their success under a ban is
mostly what they already did without being asked."** It was found after seeing the data, its novelty has not
been checked, and only one prompt wording was tested. The three authors have not yet agreed on any framing.

**Deadlines.** Submit-or-hold decision on 28 December 2026. ARR deadline (for ACL 2027) on 4 January 2027.

---

## 2. Words used in this project

| Term | Meaning |
|---|---|
| **Approach** | The set of constructs, modules and calls a program uses (for example `sort`, `dict`, `math`), read from its syntax tree. Input/output code is ignored |
| **Diversity** (`distinct_approach`) | How many different approaches appear among a fixed number of **correct** programs for one problem |
| **pass@1, sampled** | Share of random samples that pass all tests. "Greedy" pass@1 uses the single most likely answer |
| **Approach ban** (`sban`) | "Do not use X", where X is an approach-level feature. The main experiment, 263 problems |
| **Syntax ban** (`sban-syn`) | The same for syntax (for, while, comprehension, lambda, stepped slice, nested loop). Reported separately, because replacing `for` with `while` is a rewrite, not a new approach. 249 problems |
| **Success under a ban** | The program passes all tests **and** does not use the banned feature |
| **Self-evident control** (`ctl-self`) | Bans something no human solution of that problem uses. It measures the harm of adding any constraint. 357 problems |
| **Neutral control** (`ctl-neutral`) | Adds a harmless sentence to the prompt. 358 problems |
| **Prefix control** (`ctl-prefix`) | States no ban, but starts the answer with the first lines of a human solution that avoids the feature. 263 problems |
| **Ban cost** (`cost_vs_self`) | Success under the self-evident control minus success under the real ban |
| **Retention** | Success under a ban divided by the normal pass rate on the same problems |
| **H-wide / H-narrow** | Fine-tuned on 4 human solutions per problem, from 4 *different* approach clusters, or all from the *largest* cluster |
| **`-pt` / `-cp`** | `-pt`: the pretrained (not instruction-tuned) model with a completion-style prompt. `-cp`: the instruct model with that same prompt, as a control |
| **ECE** | Calibration error: the gap between stated confidence and actual accuracy |

Intervals in square brackets are 95% intervals. For differences and coefficients, an interval that
contains 0 means no clear effect was detected.

---

## 3. What we wanted to do

### 3.1 Version 1 (early November): "Calibration is blind to collapse"

Claim ([plan.md](plan.md)): fine-tuning makes small code models more accurate and better calibrated,
while they cover fewer of the ways humans solve problems, and standard metrics cannot see it.

**Why it was dropped, 15 November.** Three reasons:

1. **The first result went the other way.** Fine-tuning Qwen on human solutions made it *more* diverse.
2. **That result was reported as already published**: Skobelev et al. (arXiv 2609.16454) and Karouzos
   et al. (arXiv 2604.16027), according to our plan.
3. **The calibration point was weak.** ECE was about 0.62 before and after, so confidence was nearly
   useless to begin with.

### 3.2 Version 2 (from 15 November): "Narrow models are brittle"

Claim ([newplan.md](newplan.md)):

> How many distinct ways a code model can solve a problem predicts whether it still succeeds when its
> favourite way is ruled out. Accuracy and confidence do not predict this. The training data decides
> how narrow the model is, and the narrowing can be caused, measured and undone.

| Sub-claim | Statement |
|---|---|
| **C1** | Diversity predicts success under constraints, at matched pass@1 |
| **C2** | The effect is causal: narrow the data and the model becomes brittle; widen it and it recovers |
| **C3** | Models stay confident when they are stuck |

Rules written before the results came in:

- **Kill check 1 (22 Nov).** The fine-tuned Qwen is more diverse than the released one. If it does not
  beat it under bans, after subtracting the self-evident control, stop.
- **Kill check 2 (6 Dec).** H-narrow must be less diverse than H-wide **and** worse under bans.
- **28 Dec.** Submit or hold. "Do not submit a thin version."

---

## 4. What we built and ran

### 4.1 Data

| Item | Value |
|---|---|
| Source | IBM Project CodeNet, AtCoder problems with English statements |
| Evaluation problems | 500, each with 100 to 300 accepted human Python solutions (139,416 in total) |
| Tests | 2 to 7 per problem; most have 3. A test is kept only if at least 80% of 10 probed human solutions pass it |
| First fine-tuning set | 5,968 examples: **748 problems, up to 8 solutions each** (see the note below) |
| H-wide and H-narrow sets | 2,804 examples each: the same 701 problems, 4 solutions each. 136 solutions appear in both sets |

> **Mismatch to fix in the paper.** The plans and the November report describe the first
> fine-tuning set as about 1,500 problems × 4 solutions, and the plan says all regimes have the same
> size. The files say otherwise (748 × 8, against 701 × 4). H-wide vs H-narrow is still a matched pair.
> The first fine-tuned Qwen is **not** size-matched to them.

### 4.2 The 11 model conditions

| Condition | What it is | Sampled pass@1 | Greedy pass@1 |
|---|---|---|---|
| `qwen` base | Released instruct model | 0.179 | 0.258 |
| `qwen` step-1119 | Fine-tuned on the first human set | 0.166 | 0.228 |
| `qwen.hwide` | Fine-tuned on varied solutions | 0.167 | 0.222 |
| `qwen.hnarrow` | Fine-tuned on uniform solutions | 0.183 | 0.208 |
| `qwen-cp` | Instruct, completion prompt | 0.145 | 0.250 |
| `qwen-pt` | Pretrained, completion prompt | 0.085 | 0.212 |
| `deepseek` base | Released instruct model | 0.167 | 0.232 |
| `deepseek.hwide` | Fine-tuned on varied solutions | 0.125 | 0.178 |
| `deepseek.hnarrow` | Fine-tuned on uniform solutions | 0.139 | 0.182 |
| `deepseek-cp` | Instruct, completion prompt | 0.156 | 0.202 |
| `deepseek-pt` | Pretrained, completion prompt | 0.053 | 0.148 |

Five intermediate checkpoints of the first Qwen fine-tuning were also evaluated without bans.

### 4.3 How a condition is measured

1. **Sample.** 256 answers per problem at temperature 1.0 plus one greedy answer, without a ban. Then 64
   answers per problem in each of the five ban and control suites.
2. **Judge.** Every program runs in a sandbox against the tests (6 s and 1 GB per test).
3. **Measure diversity**, on correct programs only, always on equal-sized random draws. A model
   therefore gets no credit for simply having more correct answers.
4. **Compare**, paired by problem, with bootstrap intervals.

In total: 16 checkpoints without bans (about 2.05 million samples) and 55 ban or control runs (about
1.05 million samples).

### 4.4 How a ban is chosen

One ban per problem, the same for every model. It is the most common feature among those used by at least
30% and avoided by at least 20% of the human solutions, so the problem is known to be solvable without it.

The mix of approach bans: `max/min` 72, dictionary 29, sort 25, `sum` 24, `math` 15, `collections` 15,
`join` 15, `count` 14, `abs` 12, set 12, `pow` 9, `find` 6, recursion 5, other 10.

### 4.5 Training settings

Full fine-tuning, 3 epochs, learning rate 1e-5, effective batch size 16, one seed.

---

## 5. What we found

### 5.1 Fine-tuning on human code widens a model (version 1 result)

Released Qwen vs the first fine-tuned Qwen, on the 164 problems where both have at least 20 correct
programs:

| Measure | Change |
|---|---|
| Distinct approaches (out of 20 programs) | +1.31 [+0.88, +1.75] |
| Share of human solutions covered | +0.066 [+0.045, +0.088] |
| Sampled pass@1 (all 500 problems) | −0.013 [−0.023, −0.002] |

The path was not smooth. Early in training, sampled accuracy fell to 0.08 while diversity jumped, then
both partly came back.

### 5.2 Kill check 1: more diversity did not help under bans

| Approach bans, fine-tuned minus released Qwen | Difference |
|---|---|
| Success under the ban | −0.009 [−0.020, +0.002] |
| Ban cost beyond the self-evident control | −0.000 [−0.011, +0.011] |
| Correct ban-free programs among unrestricted samples | −0.005 [−0.016, +0.006] |

**Not met.** By the plan's rule this was a stop. The team continued to the cleaner H-wide vs H-narrow
test. We have no written record of the reasoning, and the paper should be open about this.

### 5.3 Kill check 2: the key experiment

H-wide and H-narrow use the same problems and the same number of human solutions. Only the variety of
the solutions differs.

| H-narrow minus H-wide | Qwen | DeepSeek |
|---|---|---|
| Distinct approaches | **−2.58** [−2.86, −2.31] | **−2.35** [−2.65, −2.05] |
| Sampled pass@1, no ban | +0.016 [+0.007, +0.025] | +0.014 [+0.007, +0.021] |
| Success under approach bans | +0.001 [−0.009, +0.011] | +0.009 [+0.002, +0.016] |
| Ban cost beyond the self-evident control | +0.010 [−0.001, +0.021] | +0.003 [−0.007, +0.013] |
| Retention, wide vs narrow | 0.613 vs 0.577 | 0.601 vs 0.626 |

- **Diversity half: passed clearly.** The data controls how narrow the model is.
- **Ban half: not met, in both families.** The narrow model is not detectably worse under bans. In DeepSeek
  its success is slightly *higher*, in line with its higher normal pass rate.
- **A caution.** For Qwen, the ban cost leans in the predicted direction (+0.010) and its interval only
  just includes 0. DeepSeek does not repeat it.
- The narrow models were slightly *more* accurate by sampled pass@1, so the pair is close but not
  perfectly matched.

### 5.4 Pretrained vs instruct models

With the same completion prompt, the pretrained models use about 2.1 more distinct approaches than the
instruct models (2.4 more for Qwen against its normal chat prompt). They keep a similar share of their
success under approach bans: 54% vs 52% for Qwen and 67% vs 68% for DeepSeek. They are also far less
accurate, so this comparison is confounded.

### 5.5 Main regression: diversity does not significantly predict success

A mixed-effects logistic regression over the 11 conditions. Each row of data is one model on one problem.
Diversity is measured on one half of the unrestricted samples, and ban success on fresh samples.
Coefficients are changes in log-odds per standard deviation.

| Predictor of success under approach bans | Coefficient |
|---|---|
| **Diversity** | **+0.050 [−0.045, +0.146]** |
| Normal pass rate on that problem | +0.915 [+0.825, +1.005] |
| Greedy confidence | +0.067 [+0.002, +0.133] |
| Extra effect of diversity under a ban, compared with the self-evident control | +0.068 [−0.030, +0.167] |

- The result stays null for each family alone, when any one condition is left out, and with a stricter
  diversity measure.
- **Two secondary measures show small effects**: use of rare human features (+0.082 [+0.008, +0.156]; extra
  effect under a ban +0.097 [+0.017, +0.177]) and the extra effect of distinct syntax trees (+0.088
  [+0.002, +0.173]). Many measures were tested and these are not corrected for that. Treat them as leads,
  not findings.
- **Greedy confidence has a coefficient of similar size** (+0.067), and its interval just excludes 0. So this
  table does not show that confidence is useless while diversity is not, or the reverse. Both are small next to
  the pass rate.
- **The average hides opposite effects.** See section 5.9.
- **Coverage is limited.** Only 696 of 2,893 model-problem pairs (95 of 263 problems) have enough correct
  programs to measure diversity.

### 5.6 Calibration: success falls, confidence does not

Average over the six released-model conditions, approach bans:

| | Without ban | With ban | Change beyond the self-evident control |
|---|---|---|---|
| Greedy success | 0.167 | 0.102 | −0.070 [−0.094, −0.048] |
| Confidence | 0.862 | 0.853 | −0.002 [−0.004, +0.001] |

- The raw drop is 0.065. It becomes 0.070 beyond the control because success rose by 0.005 under the control.
- These 263 problems are harder than the full set: without a ban, greedy success is 0.167 here against 0.217 on
  all 500.
- Calibration error rises by 0.056 [+0.033, +0.078], because accuracy falls while confidence stays put.
- **"Confident but stuck" in its strong form is not supported.** 20% of failures under a ban are
  high-confidence, against 23% of failures without one. Models are overconfident everywhere, not
  especially when stuck.
- Confidence is a weak predictor of success under a ban (AUROC 0.61, where 0.5 is chance). The normal pass
  rate reaches 0.91.
- **Tuned Qwen models (added 23 December):** the same pattern. H-wide and H-narrow do not detectably
  differ in how much a ban changes success (−0.023 [−0.061, +0.015]), confidence (−0.004 [−0.009, +0.001])
  or calibration error (+0.019 [−0.021, +0.058]). The DeepSeek versions were not scored, because their
  checkpoints were not on the Drive we used.

### 5.7 What the controls show

- **Bans have a real cost.** Success falls to roughly 50 to 70% of normal under approach bans. Under the
  self-evident control most models keep 94% or more. The exceptions are `qwen-pt` (82%), `qwen-cp` (86%)
  and `deepseek-pt` (90%).
- **Models often ignore the ban.** 19 to 32% of answers use the forbidden approach. For syntax bans it is
  38 to 48%.
- **All fine-tuned models break bans more often than their released model**, though for DeepSeek under
  approach bans the gap is under 1 point. Tuning on raw solutions may weaken instruction following, which
  confounds comparisons with released models. H-wide vs H-narrow is less exposed.
- **A human head start helps.** With the first lines of a human solution and no stated ban, success is well
  above the banned-prompt level for all 11 conditions. This hints that models often *will not choose* another
  route rather than *cannot* follow one. The first lines also give away part of the answer, so this is not proof.
- **An observation worth checking.** For released Qwen, 6.7% of *unrestricted* samples are already correct and
  free of the banned feature. Asking for this explicitly gives only 7.5%. The ban prompt may barely redirect
  the model.

### 5.8 Mechanism pilot

The question was whether an unused approach is erased from the model or still inside it. Simple probes on
Qwen's internal activations can read which approach the model will use before it writes any code (AUC 0.74
to 0.99). The two probes aimed at the actual question, approaches the pretrained model uses and the
instruct model does not, found nothing (corrected p = 0.35 to 0.83, about 80 problems). This was not
continued.

### 5.9 Checks after an outside review (23 December, post hoc)

Another AI model (Claude Fable) reviewed this document. Its main objection was that many bans do not really bind,
because the model was not relying on the banned feature. We tested its points on the saved data. **All of this was
done after seeing the results.** Approach bans unless stated.

**A. The ban prompt barely changes what is written.** Average over the 11 conditions:

| | No ban | With ban | Change |
|---|---|---|---|
| Uses the banned feature | 28.1% | 25.5% | −2.6 points [−3.3, −1.9] |
| Correct and ban-free, all 263 problems | 5.5% | 5.7% | +0.3 points [−0.0, +0.6] |
| Correct and ban-free, 53 problems where the ban binds | 5.7% | 7.3% | +1.7 points [+0.6, +2.9] |

No condition moves by more than 0.8 points on the second row. A ban "binds" when at least half of the models' own
correct programs, written without a ban, use the feature.

**B. Diversity matters in opposite directions, mostly through what the model already does.** Same regression as in 5.5:

| Pairs used | Effect of diversity |
|---|---|
| All (696) | +0.050 [−0.045, +0.146] |
| Model uses the feature in at least 50% of its correct programs (268) | **+0.365 [+0.190, +0.540]** |
| The same pairs, given how often the model already avoids the feature | +0.036 [−0.108, +0.180] |
| Model uses it in 50% or less (437) | −0.110 [−0.181, −0.039] |
| All, given the success expected if the ban were ignored | −0.004 [−0.062, +0.054] |

(Pairs at exactly 50% are in both groups.) Syntax bans show the same signs. There, a small effect remains after the
control on binding pairs: +0.141 [+0.037, +0.244]. The first control is debatable: already having ban-free programs may
be the very way in which diversity would help. So the result says *how* diversity goes with success, not that it is irrelevant.

**C. H-narrow vs H-wide on binding bans is undecided.** On the 41 binding problems (both families together), the share
of success kept under a ban is 0.35 for narrow and 0.42 for wide: −0.070 [−0.165, +0.031]. The narrow model's extra ban
cost is +0.039 [+0.003, +0.072], but it also starts from a higher pass rate there (+0.037), and its success under
the ban is about equal (−0.006 [−0.026, +0.016]).

**D. The overall null is not tight.** Both families together, the extra ban cost of H-narrow is +0.007 [−0.001, +0.014],
against a ban cost of 0.035 for H-wide. A relative increase of up to about 40% is not excluded.

**E. Noise in diversity does not explain the null.** Its split-half reliability is 0.90 after the covariates, and 0.62
within a problem and condition.

**F. Confidence does not react even when the model really switches.** When the greedy answer used the feature without a
ban and avoided it with one (231 pairs, 9 scored conditions), confidence changed by +0.002 [−0.005, +0.010] while success
fell by 0.071 [−0.125, −0.018].

---

## 6. Verdict on each claim

| Claim | Verdict | Why |
|---|---|---|
| Training data controls how narrow a model is | **Supported** | Large effect in both families. Per our plan, related work already shows similar things |
| **C1** Diversity predicts success under bans | **Not supported** | +0.050 [−0.045, +0.146] overall. Positive where the ban binds (+0.365), but mostly explained by ban-free programs the model already writes (5.9) |
| **C2** Narrowing causes brittleness | **Not supported** | Ban half of kill check 2 not met in either family. On binding bans the test is too small to decide (5.9) |
| **C3** Models stay confident when stuck | **Partly supported** | Confidence does not react to bans. This holds even when the model really switches approach (5.9). But high-confidence failures are not more common under bans |
| Narrowing can be undone | **Not tested as planned** | Interpolation and DivSFT were not run |

**What the paper could claim, option 1 (constraint following, looks stronger):** small code models largely ignore
"do not use X". Success under a ban is mostly the correct, ban-free programs they already wrote unprompted, and
confidence does not notice. Needs a novelty search and a second prompt wording.

**Option 2 (diversity null):** solution diversity can be moved a lot through training data, without a
detectable change in robustness to approach bans. Per-problem accuracy is what predicts robustness, and
confidence hardly changes when a ban is added.

**What it must not claim:** that diversity has *no* effect. The correct wording is "no detectable effect",
with the interval next to it.

---

## 7. What went wrong and how it was handled

| Problem | Effect | Resolution |
|---|---|---|
| The first DeepSeek base run was garbled | Its accuracy was far too low (0.055 vs 0.186 on a 100-problem check) | Redone on another machine on 8 Dec and verified. The old numbers are not used |
| A generated program was a fork bomb | It crashed the PC's Linux system during judging on 6 Dec | The sandbox now limits processes (256) |
| A smoke test wrote into the real results | 5 problems of one run had 8 samples instead of 64 | The run was redone. The conclusion was the same |
| The report step crashed with more than 5 models | Figures only, no data affected | Fixed. `fig1` and `fig2` reuse colours, so they are **not usable in the paper** |
| Whole-answer temperature scaling hit the edge of its search range | Those scaled ECE values are invalid | Marked in the summary. Do not report them |

**Checks on the data.** Runs made on other machines were checked for completeness, their metrics were
recomputed, and a sample of programs was judged again on this PC. All re-judged programs agreed: 6,400
(Qwen H-wide/H-narrow), 18,560 (DeepSeek), 7,680 (DeepSeek base redo) and 11,776 (last 17 Colab runs).

---

## 8. Weak points and open problems

**The measurement**

1. **The clusters have not been checked by a human.** The planned 20-problem hand check has not been
   marked. Every diversity number rests on this definition of "approach". This is the most important missing step.
2. **"Approach" is a syntactic proxy.** Banning `max/min` (72 of 263 bans) or `abs` often needs only a small
   rewrite, not a new algorithm. A reviewer can say we did not test real alternative strategies.
3. **Low accuracy.** The models solve 5 to 18% of samples, and a third or more of the problems are never
   solved. Success under bans is 2 to 7%, which leaves little room to see differences.
4. **Selection.** Diversity needs several correct programs, so the regression covers mostly easy problems.
5. **Noise.** Diversity is estimated from only 10 correct programs, which can pull its coefficient towards 0.
   A later check suggests this is not the main reason for the null (section 5.9 E).

**The design**

6. **One training seed** per fine-tuned model.
7. **One main prompt** wording. The planned second prompt was not run.
8. **Two small models, one language, one benchmark.**
9. **Imperfect matching.** H-narrow is slightly more accurate than H-wide by sampling.
10. **Confidence is crude.** Average token probability is not meant to be the chance that a program is correct,
    so high ECE is partly built in.
11. **Success needs both obeying and solving.** A model can fail for either reason.

**The story**

12. **Our own stop rules were not met, and we continued.** The paper has to report this honestly.
13. **The reframing came after seeing the data.** It should be presented that way.
14. **Related work needs a fresh check.** The descriptions of prior papers here come from our plan and were not
    re-verified for this document. We have no record that the planned full reading of the six key papers was done.
15. **A possible weak positive trend.** On the summary table (one point per condition), more diverse conditions
    tend to keep slightly more success (rank correlation about 0.6 in each family). That is only 6 and 5 points,
    calculated after the fact, and the low-accuracy pretrained models sit at the top. It is not evidence, but it is
    another reason not to write "no effect".

**Planned but not done:** self-distillation rounds, weight interpolation, DivSFT, RL, larger models, each model's
own-favourite ban, second prompt, the full mechanism study, the SQL control and Llama (both from version 1).

---

## 9. Questions for the second opinion

1. **Is the null convincing?** Do sections 5.3, 5.5 and 5.9 support "no detectable effect", or was the experiment too weak
   to find a realistic one?
2. **Which framing in section 6 is worth a paper, and where** (ACL main, Findings, a workshop, another venue)? Is
   option 1 new, given existing work on instruction following and negative constraints? Or is it a "stop", as our plan says?
3. **Is the ban a fair test of the idea?** If most bans need only small rewrites, did we test brittleness at all? Would a
   re-analysis limited to bans that force a different algorithm be meaningful with the data we have?
4. **Is Qwen's +0.010 [−0.001, +0.021] a warning sign?** How should it be reported next to DeepSeek's +0.003?
5. **Which further analyses or runs would strengthen the paper most?** Section 5.9 already covers binding bans, obedience
   and noise. Open: a second prompt wording, a formal equivalence test, a larger model.
6. **Is there a better story in these results?** For example, that models barely react to bans (section 5.7), or that
   confidence does not notice constraints (section 5.6).
7. **Submit on 4 January or hold?** What is the minimum that must be done first?
8. **Is anything here wrong, overstated or missing?**

---

## 10. What is left before the deadline

| Task | Who | Needed for submission? |
|---|---|---|
| Agree on the claim and framing | All three | Yes, before writing |
| Mark the 20-problem hand check (`results/report/hand_check.md`) | Planned: Sanchary, with a second marker | Yes |
| Re-check related work | Planned: Dipto | Yes |
| Formal equivalence test with a stated margin | Not assigned | For option 2. CPU only |
| Novelty search and a second prompt wording (new GPU runs) | Not assigned | For option 1 |
| Paper figures and results tables | Planned: Fabia, Sanchary | Yes. Current figures are not usable |
| Correct the training-set description (section 4.1) | Not assigned | Yes |
| Write the draft | Dipto | Yes. Not started |
| Submit-or-hold decision, 28 Dec | Dipto | Yes |
| Confidence for DeepSeek H-wide/H-narrow | Whoever has the checkpoints | No. Otherwise state "Qwen only" |
| Self-distillation, interpolation | None | No. Not advised, as there is no effect to undo |

If self-distillation and interpolation stay cut, every planned run is finished and option 2 needs no further GPU run. Option 1 needs the second prompt.

---

## 11. Timeline

| Date (2026) | What happened |
|---|---|
| Early Nov | Version 1 plan and pipeline. Qwen fine-tuned and sampled on Colab |
| 15 Nov | First Qwen results: fine-tuning raised diversity. Version 1 dropped, version 2 written and coded the same day. RL and larger models cut, mechanism piece redesigned |
| 15 Nov to 5 Dec | GPU work on a Colab A100: first ban runs, H-wide and H-narrow for Qwen, mechanism pilot |
| 22 Nov | Planned date of kill check 1. Evaluated from the results pushed on 5 Dec: **not met** |
| 5 Dec | Code and results pushed to GitHub |
| 6 Dec | Ban runs for Qwen H-wide/H-narrow on an RTX 4080 Super. Kill check 2 for Qwen: **diversity yes, bans no**. Fork-bomb crash, sandbox fixed. Pretrained Qwen ban runs on an RTX 5070 Ti |
| 8 Dec | DeepSeek H-wide/H-narrow trained and tested on a DGX Spark: **same outcome as Qwen**. Garbled DeepSeek base found and redone |
| 22 Dec | DeepSeek base redo verified. Last 17 runs finished on Colab, verified and merged. Regression with all 11 conditions: **null**. Calibration for the six released-model conditions |
| 23 Dec | Calibration for the three tuned Qwen models. This document, an outside review of it, and the checks in 5.9 |
| **28 Dec** | **Submit-or-hold decision** |
| **4 Jan 2027** | **ARR deadline** |

---

## 12. Where everything is

Repository: `code_colapse`, branch `dgx-run`. Paths are relative to its top folder.

| Path | Content |
|---|---|
| [plan.md](plan.md), [newplan.md](newplan.md) | Version 1 and version 2 plans |
| [README.md](README.md) | Technical manual: commands and metric definitions |
| `src/collapse/` | The pipeline: data, sampling, sandboxed judging, scoring, fine-tuning, diversity metrics, report |
| `analysis/` | Later analyses, kept outside the package |
| `tests/` | Automated tests |
| `notebooks/colab_rest.ipynb`, `scripts/` | Runners for Colab, WSL and DGX |
| `results/tasks/` | Problems, bans, human solutions and training sets |
| `results/runs/<suite>/<model>/<checkpoint>/` | Raw samples, judgements and metrics. `py` is the suite without a ban |

**Which file supports which result:**

| Section | Result file | Script |
|---|---|---|
| 4.2, 5.1 | `results/report/py_curve.csv`, `stats.json` | `collapse report` |
| 5.2 to 5.4, 5.7 | `results/analysis/regime_bans/*.md`, `results/report/shared_ban.csv` | `analysis/regime_bans.py` |
| 5.2, 5.7 (unrestricted samples) | `results/analysis/shared_ban/summary.md` | `analysis/shared_ban.py` |
| 5.5 | `results/analysis/ban_regression/summary.md` | `analysis/ban_regression.py` |
| 5.6 | `results/analysis/ban_calibration/summary.md`, `summary_tuned.md` | `analysis/ban_score.py` (GPU), `analysis/ban_calibration.py` |
| 5.9 | `results/analysis/review_checks/summary.md` | `analysis/review_checks.py` |
| 5.8 | `results/analysis/mech/probes_qwen-pt_base__qwen_base.md` | `analysis/mech/` |

**Not in the repository:** model checkpoints. The three tuned Qwen checkpoints used here are on Google Drive. The
location of the DeepSeek H-wide/H-narrow checkpoints is unknown.

**Safety.** The samples are untrusted, model-written programs. Judge them only through the sandbox, on Linux or WSL2,
started as root so that each program is dropped to an unprivileged user.
