"""Command line: `collapse <step> [options]`. Every step is resumable and skips finished work.

Data      ingest-codenet  build-tasks  build-bird  hand-check  build-regimes  self-data  build-ban-pairs
GPU       sample  score  sft  interpolate
CPU       judge  metrics  human  ban-tasks  shared-bans  wording-tasks  report
Combined  eval   (sample + judge + score + metrics for one or more checkpoints)
"""
from __future__ import annotations

import argparse
import sys

from . import config
from .io import read_jsonl, write_jsonl

SHARED = ("sban", "sban-syn", "ctl-self", "ctl-neutral", "ctl-prefix",  # plan v2: same tasks for every model
          # 24 Dec: the ban-following runs. free = the ban problems with no ban (each model's own
          # baseline); the other three state the sban ban in a different place or wording.
          "free", "sban-end", "sban-strong", "sban-sys")
# Suites sampled from the py checkpoints: a changed prompt, or the training problems ("train",
# used to collect a model's own correct solutions).
BAN_SUITES = ("ban",) + SHARED + ("train",)
SUITES = ("py", "sql") + BAN_SUITES


def _tasks(P, suite, model=None):
    if suite == "py":
        return list(read_jsonl(P.tasks / "eval.jsonl"))
    if suite == "sql":
        return list(read_jsonl(P.tasks / "sql_eval.jsonl"))
    if suite in SHARED:
        return list(read_jsonl(P.tasks / f"{suite}.jsonl"))
    if suite == "train":
        return list(read_jsonl(P.tasks / "train_eval.jsonl"))
    return list(read_jsonl(P.tasks / f"ban_{model}.jsonl"))


def _weights(cfg, P, suite, model, ckpt):
    if ckpt.startswith("boost-"):  # attention boost: the released weights, changed only while sampling
        return config.hub(cfg, model)
    # The ban experiment samples the Python checkpoints under a new prompt.
    return P.weights(cfg, "py" if suite in BAN_SUITES else suite, model, ckpt)


def _ckpts(P, suite, model, spec: str) -> list[str]:
    """'base,step-000100' | 'all' (base + every finished checkpoint) | 'last' | 'interp'."""
    src = P.ckpt_root / ("py" if suite in BAN_SUITES else suite) / model
    done = sorted(p.name for p in src.iterdir() if (p / "DONE").exists()) if src.exists() else []
    steps = [c for c in done if c.startswith("step-")]
    if spec == "all":
        return ["base"] + steps
    if spec == "last":
        return steps[-1:]
    if spec == "interp":
        return [c for c in done if c.startswith("interp-")]
    if spec == "ends":
        return ["base"] + steps[-1:]
    return spec.split(",")


def _hs(P, cfg, suite):
    if suite != "py":
        return None
    from .analyze import human_spaces

    return human_spaces(P.tasks / "humans.jsonl.gz", cfg)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="collapse", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step")
    ap.add_argument("--config", default=None, help="yaml with overrides of default.yaml")
    ap.add_argument("--model", default=None, help="key in cfg.models (qwen, deepseek, llama)")
    ap.add_argument("--suite", default="py", choices=SUITES)
    ap.add_argument("--ckpt", default="base", help="name, comma list, or all | last | ends | interp")
    ap.add_argument("--source", default=None, help="ingest-codenet: local tar.gz (default: stream the URL)")
    ap.add_argument("--limit", type=int, default=None, help="only the first N tasks (smoke tests)")
    ap.add_argument("--n", type=int, default=None, help="samples per task (default cfg.sampling.n)")
    ap.add_argument("--data", default=None, help="sft: training file, 'hnarrow' means tasks/sft_hnarrow.jsonl; "
                                                 "self-data: name of the file to write")
    ap.add_argument("--init", default=None, help="sft / interpolate: start from the last checkpoint of this "
                                                 "model or regime instead of the released weights")
    ap.add_argument("--top-only", action="store_true", help="self-data: keep only each problem's most common approach")
    a = ap.parse_args(argv)

    cfg = config.load(a.config)
    P = config.Paths(cfg)
    step = a.step

    if step == "ingest-codenet":
        from .data import codenet

        codenet.ingest(a.source or cfg.codenet.url, P.codenet)
        return
    if step == "build-tasks":
        from .data import codenet

        codenet.build(P.codenet / "codenet.sqlite", P.tasks, cfg)
        return
    if step == "build-train":
        from .data.train_rebuild import rebuild_train

        rebuild_train(P.codenet / "codenet.sqlite", P.tasks, cfg)
        return
    if step == "build-bird":
        from .data import bird

        bird.build(P.bird, P.tasks, cfg)
        return
    if step == "build-regimes":
        from .data import regimes

        regimes.build(P.codenet / "codenet.sqlite", P.tasks, cfg)
        return
    if step == "hand-check":
        from .analyze import hand_check

        hand_check(P.tasks / "humans.jsonl.gz", _hs(P, cfg, "py"), P.report / "hand_check.md", seed=cfg.diversity.seed)
        return
    if step == "human":
        from .analyze import human_metrics

        print(human_metrics(P.tasks / "humans.jsonl.gz", P.root / "runs" / "py" / "_human", cfg, _hs(P, cfg, "py")))
        return
    if step == "shared-bans":
        from collections import Counter

        from .analyze import shared_ban_tasks

        for suite, rows in shared_ban_tasks(_tasks(P, "py"), P.tasks / "humans.jsonl.gz", cfg).items():
            write_jsonl(P.tasks / f"{suite}.jsonl", rows)
            mix = Counter(r["ban"]["feature"] for r in rows if r.get("ban")).most_common()
            print(f"{suite}: {len(rows)} tasks", mix)
        return
    if step == "build-ban-pairs":
        from .data import ban_pairs

        for k, v in ban_pairs.build(P.tasks, cfg).items():
            print(f"{k}: {v}")
        return
    if step == "wording-tasks":
        from .analyze import wording_tasks

        for suite, rows in wording_tasks(_tasks(P, "py"), _tasks(P, "sban"), _tasks(P, "sban-syn")).items():
            write_jsonl(P.tasks / f"{suite}.jsonl", rows)
            print(f"{suite}: {len(rows)} tasks")
        return
    if step == "report":
        from . import report

        report.run(P, cfg)
        return

    if not a.model:
        sys.exit("--model is required for this step")

    if step == "sft":
        from . import sft

        suite = a.suite if a.suite == "sql" else "py"
        data = cfg.sft.data or P.tasks / ("sft_train.jsonl" if suite == "py" else "sql_train.jsonl")
        if a.data:
            data = P.tasks / f"sft_{a.data}.jsonl" if "/" not in a.data and "." not in a.data else a.data
        sft.train(data, _init(cfg, P, suite, a), P.ckpt_root / suite / a.model, cfg)
        return
    if step == "self-data":
        from .data import regimes

        if not a.data:
            sys.exit("self-data needs --data <name>; it writes tasks/sft_<name>.jsonl")
        ref = P.tasks / "sft_hwide.jsonl"
        size = sum(1 for _ in read_jsonl(ref)) or None  # same number of examples as H-wide
        for ckpt in _ckpts(P, "train", a.model, a.ckpt)[:1]:
            regimes.self_data(_tasks(P, "train"), P.run("train", a.model, ckpt), P.tasks / f"sft_{a.data}.jsonl",
                              cfg, size=size, top_only=a.top_only)
        return
    if step == "interpolate":
        from . import sft

        last = _ckpts(P, "py", a.model, "last")
        if not last:
            sys.exit("no finished SFT checkpoint to interpolate with")
        # default: alpha mixes the released weights (0) with this model's last checkpoint (1);
        # with --init, alpha = 0 is the last checkpoint of that other regime (narrow -> wide)
        out = sft.interpolate(_init(cfg, P, "py", a), P.ckpt_root / "py" / a.model / last[0],
                              list(cfg.interpolate.alphas), P.ckpt_root / "py" / a.model)
        print("\n".join(map(str, out)))
        return
    if step == "ban-tasks":
        from .analyze import ban_tasks

        last = _ckpts(P, "py", a.model, "last")
        if not last:
            sys.exit("ban-tasks needs a finished SFT checkpoint with metrics")
        rows = ban_tasks(_tasks(P, "py"), P.run("py", a.model, last[0]), P.tasks / "humans.jsonl.gz", cfg)
        write_jsonl(P.tasks / f"ban_{a.model}.jsonl", rows)
        from collections import Counter

        print(f"{len(rows)} ban tasks for {a.model}:", Counter(r["ban"]["feature"] for r in rows).most_common())
        return

    if step not in ("sample", "judge", "score", "metrics", "eval"):
        sys.exit(f"unknown step: {step}")
    stages = ["sample", "judge", "score", "metrics"] if step == "eval" else [step]
    if a.suite in BAN_SUITES and step == "eval":
        stages = [s for s in stages if s != "score"]
    hs = None
    for ckpt in _ckpts(P, a.suite, a.model, a.ckpt):
        tasks = _tasks(P, a.suite, a.model)[: a.limit]
        run_dir = P.run(a.suite, a.model, ckpt)
        n = a.n or (cfg.cost.n if a.suite == "ban" else cfg.ban.free_n if a.suite == "free"
                    else cfg.ban.n if a.suite in SHARED
                    else cfg.regimes.self_n if a.suite == "train" else None)
        style = config.style(cfg, a.model)
        for stage in stages:
            print(f"== {stage} {a.suite}/{a.model}/{ckpt} ({len(tasks)} tasks)", flush=True)
            if step == "eval" and stage in ("sample", "score"):
                # vLLM keeps most of the GPU until its process exits, so GPU stages of a
                # combined run each get a fresh process.
                _subprocess(argv, stage, ckpt)
            elif stage == "sample" and ckpt.startswith("boost-"):
                from . import boost

                boost.run(tasks, _weights(cfg, P, a.suite, a.model, ckpt), run_dir, cfg, boost.factor(ckpt), n=n, style=style)
            elif stage == "sample":
                from . import sample

                sample.run(tasks, _weights(cfg, P, a.suite, a.model, ckpt), run_dir, cfg, n=n, style=style)
            elif stage == "judge":
                from . import judge

                judge.run(tasks, run_dir, cfg, P.bird)
            elif stage == "score":
                from . import score

                score.run(tasks, _weights(cfg, P, a.suite, a.model, ckpt), run_dir, cfg, style=style)
            elif stage == "metrics":
                from . import analyze

                if a.suite in BAN_SUITES:
                    m = analyze.ban_summary(run_dir)
                else:
                    hs = hs if hs is not None else _hs(P, cfg, a.suite)
                    m = analyze.metrics(tasks, run_dir, cfg, hs)
                print({k: round(v, 4) if isinstance(v, float) else v for k, v in m.items()
                       if not isinstance(v, (dict, list))})


def _init(cfg, P, suite: str, a) -> str:
    """Weights a tuning run starts from: the released model, or --init's last checkpoint."""
    if not a.init:
        return config.hub(cfg, a.model)
    last = _ckpts(P, suite, a.init, "last")
    if not last:
        sys.exit(f"--init {a.init}: no finished checkpoint")
    return str(P.ckpt_root / suite / a.init / last[0])


def _subprocess(argv, stage: str, ckpt: str):
    import subprocess

    args = list(sys.argv[1:] if argv is None else argv)
    args[args.index("eval")] = stage
    if "--ckpt" in args:
        args[args.index("--ckpt") + 1] = ckpt
    else:
        args += ["--ckpt", ckpt]
    subprocess.run([sys.executable, "-m", "collapse.cli", *args], check=True)


if __name__ == "__main__":
    main()
