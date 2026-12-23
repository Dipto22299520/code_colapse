# Solution diversity and "do not use X" in small code models

**New here? Read [PROJECT_HISTORY.md](PROJECT_HISTORY.md) first.** It explains the aim, the results, the
verdict on each claim, the weak points and what is still open. This README is the technical manual.
The current plan is [newplan.md](newplan.md); [plan.md](plan.md) is the abandoned first version.

All planned model runs are finished and their raw outputs are in `results/`, so every analysis below can
be repeated without a GPU. Model checkpoints are not in the repository.

## Repeat the analyses (CPU, Linux or WSL2)

```bash
pip install -e ".[dev]" scipy
python analysis/ban_regression.py --root results      # does diversity predict success under a ban?
python analysis/ban_calibration.py --root results     # confidence under a ban (add --tuned for tuned Qwen)
python analysis/review_checks.py --root results       # checks after the outside review; run ban_regression first
python analysis/regime_bans.py --root results --a qwen.hwide/step-000528 --b qwen.hnarrow/step-000528
```

Each rewrites its summary in `results/analysis/`. **Safety:** the samples are untrusted, model-written
programs. The commands above only parse them. Anything that runs them (`collapse judge`, `collapse eval`)
must go through the sandbox, started as root on Linux or WSL2, or in a container. Do not set
`COLLAPSE_ROOT` when running `pytest`.

The sections below describe the full pipeline. The latest Colab runner is
[notebooks/colab_rest.ipynb](notebooks/colab_rest.ipynb). Each step can be resumed and skips finished work.

## Quick start (Colab)

1. Copy this folder to Drive at `MyDrive/collapse/code`.
2. Open `notebooks/colab_run.ipynb` and pick an A100 runtime (high RAM).
3. Run the setup cells, then the sections in order. Section 3 is a 5-task smoke test. Run it before anything long.

On any machine:

```bash
pip install -e ".[dev]"            # CPU parts + tests
pip install vllm                   # GPU sampling
pytest -q                          # 37 tests; test_gpu_path and one test_mech test need torch
collapse --help
```

## Pipeline

| Step | Command | Runs on | Output |
|---|---|---|---|
| Ingest CodeNet (once) | `collapse ingest-codenet --source Project_CodeNet.tar.gz` | CPU | `codenet.sqlite`: Python submissions, problem pages, test I/O |
| Select tasks | `collapse build-tasks` | CPU | `tasks/eval.jsonl`, `humans.jsonl.gz`, `sft_train.jsonl` |
| SQL control data | `collapse build-bird` | CPU | `tasks/sql_eval.jsonl`, `sql_train.jsonl` |
| Human baseline | `collapse human` | CPU | `runs/py/_human/metrics.json` |
| Hand check of clusters | `collapse hand-check` | CPU | `report/hand_check.md` (20 tasks) |
| Evaluate a checkpoint | `collapse eval --model qwen --ckpt base` | GPU + CPU | sample, then judge, score, metrics |
| SFT | `collapse sft --model qwen [--suite sql]` | GPU | `ckpt/py/qwen/step-XXXXXX/` |
| Weight interpolation | `collapse interpolate --model qwen` | CPU/GPU | `ckpt/py/qwen/interp-0.50/` |
| Ban experiment | `collapse ban-tasks --model qwen`, then `collapse eval --suite ban --model qwen --ckpt ends` | GPU + CPU | `runs/ban/...` |
| Shared bans (plan v2) | `collapse shared-bans`, then `collapse sample` / `judge` / `metrics` with `--suite sban` (also `sban-syn`, `ctl-self`, `ctl-neutral`) | GPU + CPU | `tasks/sban.jsonl` …, `runs/sban/...`, `report/shared_ban.csv`, `stats.json["shared_ban"]` |
| Tables and figures | `collapse report` | CPU | `report/*.csv`, `fig1`–`fig6`, `stats.json` |

`--ckpt` takes a name (`base`, `step-000120`, `interp-0.50`), a comma-separated list, or
`all` (base plus every SFT checkpoint), `last`, `ends` (base and last), `interp`. `--limit N`
and `--n K` shrink a run for smoke tests. The sub-steps of `eval` (`sample`, `judge`,
`score`, `metrics`) can also be run on their own. Judging uses only the CPU, so it can run
on a CPU runtime.

Configuration lives in [src/collapse/default.yaml](src/collapse/default.yaml). To override it,
pass `--config my.yaml` containing only the keys you want to change. Set `COLLAPSE_ROOT` and
`COLLAPSE_CKPT_ROOT` to choose where results and checkpoints are written.

## What each piece of the plan maps to

| Plan | Where |
|---|---|
| 1. Headline (pass@1, ECE, diversity per checkpoint) | `analyze.metrics`, `report.headline` → `fig1_headline.png` |
| 2. Human baseline and coverage, rare vs common | `diversity/metrics.py` (`HumanSpace`), `collapse human` → `fig2_human_coverage.png` |
| 3. Cost experiment | `analyze.ban_tasks`, `diversity/features.BANS` → `fig3_cost.png`, `stats.json["cost"]` |
| 4. Mechanism (entropy by position) | `score.py`, `analyze._entropy_profile` → `fig4_entropy.png` |
| 5. Fix (interpolation) and the temperature-scaling null | `sft.interpolate` → `fig5_interpolation.png`; `calibration.temperature_scaling` → `ts_*` columns |
| SQL control | `data/bird.py` → `fig6_sql_control.png` |

## Definitions (these become the paper's methods section)

**Prompt.** There is one fixed zero-shot chat prompt per task kind, defined in
[prompts.py](src/collapse/prompts.py). The code is taken from the first fenced block of the
reply.

**Correct.** A program is correct if it gives the expected output on every kept test. The
comparison is token by token, with a 1e-6 tolerance for decimal numbers. Each test has a 6 s
limit and 1 GB of memory, and runs in a sandbox (on Colab, as the `nobody` user). Kept tests
are the parsed sample tests plus CodeNet's derived test, and a test is kept only if at least
80% of 10 probe human solutions pass it. This drops parsing errors and problems that have
special judges. An evaluation task needs at least 2 kept tests. Human solutions that fail the
kept tests are dropped, so "correct" means the same thing for humans and models.

**Calibration.** ECE (10 bins) and Brier score of the greedy answer. Confidence is the
geometric-mean token probability (`ece_tok`); the whole-sequence probability (`ece_seq`) is
also reported. Temperature scaling chooses T by NLL on half the tasks and reports ECE on the
other half. Greedy output does not depend on T.

**Diversity** is measured on correct samples only. Each program is reduced to
- `ast_hash`: the normalized AST, with local names and literal values erased;
- `approach`: the set of constructs (`c:sort`, `c:recursion`, `c:while`, ...), imported
  modules, qualified API calls, builtins and method names, without I/O boilerplate.

Per task, m = 20 correct samples are drawn 50 times (rarefaction), so a checkpoint that
solves a task more often does not get more programs to count. Human solutions on each task
are clustered once, by leader clustering on Jaccard ≥ 0.7 over approach sets, and every
checkpoint is scored against those same clusters. The metrics are:
- `distinct_approach`, `distinct_ast`, `approach_entropy`, `pairwise_dist`: how spread out
  the model's own programs are;
- `mass_coverage`: the share of human solutions whose cluster the model hits;
  `cluster_coverage`: the share of clusters hit; `soft_coverage`: the share of human
  solutions that have some model program at Jaccard ≥ τ;
- `kl_human_model`: KL(human ‖ model) over the human clusters plus a "novel" bucket;
- `rare_recall` / `common_recall`: the share of human features (used by < 10% / ≥ 10% of
  human solutions) that appear in the model's programs.

The report averages diversity over the tasks where every SFT checkpoint of the model has at
least m correct samples (`n_common` in `py_curve.csv`). Paired bootstrap CIs for base versus
last checkpoint are in `stats.json`.

**Ban experiment.** For each task, the feature banned is the bannable feature used most by the
last tuned checkpoint's correct samples (share ≥ 0.5), provided at least 10% of human
solutions do without it. Base and tuned get the same ban. A sample succeeds only if it passes
the tests and does not use the banned feature, which is checked from the program's AST.
Results are 32 samples per task, with a paired bootstrap of tuned minus base.

**Shared bans (plan v2, [newplan.md](newplan.md)).** One fixed ban per task, the same for every
model: the bannable feature used by the most human solutions, among those used by ≥ 30% and
avoided by ≥ 20% of them. Approach-level bans (`sban`: sorting, recursion, data structures,
modules, calls) are the main result; syntax-level bans (`sban-syn`: loop forms, comprehensions,
lambda, stepped slices, nested loops) are reported separately. Controls on the same tasks:
`ctl-self` bans a feature no human solution of the task uses, and `ctl-neutral` adds a neutral
sentence. Each sample is solved (passes, feature absent), violated, or complied-but-failed; 64
samples per task. `stats.json["shared_ban"]` gives each checkpoint minus base, paired by task:
`success`, and `cost_vs_self` (control success minus ban success). The no-sampling version
(filtered pass@k on the existing 256 samples) is [analysis/shared_ban.py](analysis/shared_ban.py).

## Plan v2 additions

| Plan v2 item | Command | Output |
|---|---|---|
| H-wide / H-narrow data, tests for training problems | `collapse build-regimes` (CPU, needs `codenet.sqlite`) | `tasks/sft_hwide.jsonl`, `sft_hnarrow.jsonl`, `train_eval.jsonl` |
| Train a regime | `collapse sft --model qwen.hnarrow --data hnarrow` | `ckpt/py/qwen.hnarrow/step-*` |
| Evaluate a regime | `collapse eval --model qwen.hnarrow --ckpt last` | `runs/py/qwen.hnarrow/...` |
| A model's own correct solutions | `collapse sample --suite train --model qwen`, `judge --suite train`, then `collapse self-data --model qwen --data self1` (`--top-only` for the top-cluster variant) | `tasks/sft_self1.jsonl` |
| Next self-distillation round | `collapse sft --model qwen.self2 --data self2 --init qwen.self1` | starts from the last checkpoint of `qwen.self1` |
| Narrow-to-wide interpolation | `collapse interpolate --model qwen.hwide --init qwen.hnarrow` | `ckpt/py/qwen.hwide/interp-*` (α = 0 narrow, 1 wide) |
| Pretrained models and the completion-prompt control | `collapse eval --model qwen-pt` (also `qwen-cp`, `deepseek-pt`, `deepseek-cp`) | `runs/py/<key>/base` |
| Piece 6 pilot: erased or hidden (outside the package) | `python -m analysis.mech.activations`, `.labels`, `.probes` (see below) | `analysis/mech/` under the root |
| Prefix-start control | `--suite ctl-prefix` (task file from `collapse shared-bans`) | `runs/ctl-prefix/...` |

**Regimes.** `<model>.<regime>` names a tuning run of a model key. H-wide takes 4 human solutions
from the 4 largest approach clusters of a training problem; H-narrow takes 4 from the largest
cluster. Both use only problems where both picks are possible, so they cover the same problems.
Self-distillation data is the model's distinct correct programs on the training problems,
visited in rounds until the file has as many examples as H-wide (programs repeat when a problem
has few). Each self round continues from the previous round's last checkpoint.

**Completion prompt.** Keys listed under `completion` in the config (pretrained releases, and the
instruct models as a control) get `COMPLETION_PROMPT` in [prompts.py](src/collapse/prompts.py): the
statement, one line of instructions and an open code fence. Generation stops at the closing fence.

**Prefix start.** No instruction. The answer is begun with the first 30% of the lines (at least 2)
of a human solution that avoids the approach-tier banned feature, taken from the most common
approach among such solutions. The program judged is prefix plus continuation; the ban is
checked on it but never shown.

**Piece 6, step 0 pilot ("erased or hidden?").** In [analysis/mech/](analysis/mech/), outside the
package until kill check 1 passes; run from this folder with `python -m analysis.mech.<step>`.
`activations` (GPU) saves the residual stream at the last prompt token of every eval task, every
layer (embedding output and each decoder block's output), float16, in resumable shards, using
exactly the prompt the sampler used for that model key. `labels` (CPU) labels each task from the
judged samples of a reference model A (pilot: `qwen-pt`) and a probed model B (pilot: `qwen`):
which human approach clusters each reaches, and targets such as `a_only:c:sort` (B never sorts on
this task; does A?). `probes` (CPU, numpy) fits an L2 logistic probe per layer with 5-fold
cross-validation and reports AUC against 100 label shuffles and an optional bag-of-words
baseline on the statement. Every run appends its seed, layers, token position and steering
strength (null here) to `runs_log.jsonl`. Steps 1–4 (directions, steering, patching, self-training
rounds) are not written yet.

**Cut from plan v2:** RL (GRPO) and the scale models (0.5B–7B).

**Outside the package, in [analysis/](analysis/):** the mixed-effects regression (piece 3), calibration under
constraint (piece 4) and the checks after the outside review.

**Not implemented:** DivSFT and piece 6 steps 1–4.

## Choices worth checking as a team

- **SFT data is human CodeNet solutions** (748 training problems × up to 8 solutions
  from different users, 5,968 examples; the plans say 1,500 × 4, which is not what was used). Problems whose statements near-duplicate an eval problem are excluded,
  since AtCoder reuses problems. To test a different source, such as rejection-sampled
  self-generated solutions, point `sft.data` at another jsonl with the same format.
- **SQL control uses BIRD dev, split by database** (5 databases for SFT, 6 for eval), because
  BIRD's training databases are ~30 GB. With one gold query per question there is no human
  space, so the SQL suite reports only the model's own diversity.
- **Prompts are English-only**: pages with images or a mostly Japanese statement are dropped.
  On a real slice of CodeNet, 1,816 of 3,418 problem pages qualified.
- Weight interpolation mixes the base model with the **last** SFT checkpoint.
- Base and SFT checkpoints both use the Instruct models, since the plan asks for zero-shot
  prompting.

## Compute and storage (rough)

- Sampling: 128k completions per checkpoint. With vLLM on an A100 this should take tens of
  minutes for a 1–1.5B model; measure it in the smoke test. Times are recorded in each run's
  `sample_info.json`.
- Judging: up to about 400k program runs per checkpoint before deduplication, on the
  runtime's CPUs.
- SFT: 1,119 optimizer steps for the first set, about 525 for H-wide or H-narrow, with fp32 master weights; about 30 GB of GPU
  memory for the 1.5B model.
- Checkpoints are 2.5–3 GB each in bf16, which is about 25 GB per model with interpolations.
  Once a step checkpoint has been evaluated, its weights can be deleted; keep `base` runs and
  the last checkpoint.

## Layout

```
src/collapse/
  cli.py            command line and step orchestration
  config.py         config loading and the on-disk layout (Paths)
  data/codenet.py   archive ingestion, task selection, test validation
  data/statement.py problem page -> statement + sample tests
  data/bird.py      BIRD download, split, safe read-only SQL execution
  execute.py        sandboxed program execution and output comparison
  prompts.py        the fixed prompts and code extraction
  sample.py         vLLM / HF generation (resumable chunks)
  judge.py          execution of all completions
  score.py          teacher-forced confidence and per-token entropy
  sft.py            full fine-tuning with checkpoints; weight interpolation
  diversity/        structural features and diversity / coverage metrics
  calibration.py    ECE, Brier, pass@k, temperature scaling
  analyze.py        per-run metrics, human baseline, ban tasks, hand-check sheet
  report.py         tables, statistics, figures
tests/              37 tests; fixtures are real CodeNet problem pages
```
