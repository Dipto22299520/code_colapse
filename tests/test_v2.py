"""Plan v2 pieces that need no GPU: prompt styles, prefix-start control, tuning regimes,
H-wide / H-narrow picks and self-distillation data."""
import random

import yaml

from collapse import cli, config, prompts
from collapse.data import regimes
from collapse.diversity.features import describe
from collapse.io import read_json, read_jsonl, write_jsonl
from test_pipeline import WAYS, WRONG, fence, make_root


class NoTemplate:
    chat_template = None
    eos_token = "</s>"


def test_prompt_styles():
    t = {"statement": "Add two numbers.", "ban": {"phrase": "Do not sort."}}
    comp = prompts.prompt_text(NoTemplate(), t, "completion")
    assert comp.startswith("# Problem\nAdd two numbers.") and comp.endswith("```python\n")
    assert "Constraint: Do not sort." in comp
    chat = prompts.prompt_text(NoTemplate(), t, "chat")
    assert "Reply with the complete program" in chat and not chat.endswith("```python\n")
    assert prompts.continues(t, "completion") and not prompts.continues(t, "chat")
    assert prompts.cut("print(1)\n```\nmore text") == "print(1)\n"
    # a completion-style answer is stored without fences and used as is
    assert prompts.program(t, "print(1)\n") == "print(1)"


def test_prefix_start():
    t = {"statement": "S", "prefix": "a = input()\nb = input()", "ban": {"phrase": "Do not sort.", "silent": True}}
    for style in ("chat", "completion"):
        text = prompts.prompt_text(NoTemplate(), t, style)
        assert text.endswith("```python\na = input()\nb = input()\n")
        assert "Constraint" not in text  # the ban is checked, never shown
        assert prompts.continues(t, style)
    assert prompts.program(t, "print(a + b)\n```\nThis adds.") == "a = input()\nb = input()\nprint(a + b)\n"


def test_regime_names(tmp_path):
    cfg = config.load()
    assert config.family("qwen.hnarrow") == "qwen" and config.hub(cfg, "qwen.self2") == cfg.models["qwen"]
    assert config.style(cfg, "qwen") == "chat" and config.style(cfg, "qwen-pt") == "completion"
    assert config.style(cfg, "qwen-cp") == "completion" and cfg.models["qwen-cp"] == cfg.models["qwen"]
    P = config.Paths(config.Cfg(dict(cfg) | {"root": str(tmp_path)}))
    for m in ("qwen", "qwen.hnarrow", "_human", "unknown"):
        (tmp_path / "runs" / "py" / m).mkdir(parents=True)
    assert P.models("py", cfg) == ["qwen", "qwen.hnarrow"]
    assert P.weights(cfg, "py", "qwen.hnarrow", "base") == cfg.models["qwen"]


def test_wide_narrow_picks():
    codes = [WAYS["max"]] * 6 + [WAYS["sort"]] * 3 + [WAYS["loop"]] * 2 + [WAYS["while"]]
    wide, narrow = regimes.pick_wide_narrow(codes, 3, 0.7, random.Random(0))
    n_approaches = lambda xs: len({tuple(describe(c)["approach"]) for c in xs})
    assert n_approaches(wide) == 3 and n_approaches(narrow) == 1 and len(wide) == len(narrow) == 3
    assert regimes.pick_wide_narrow(codes, 5, 0.7, random.Random(0)) is None        # only 4 clusters
    assert regimes.pick_wide_narrow([WAYS["max"]] * 2 + [WAYS["sort"], WAYS["loop"]], 3, 0.7, random.Random(0)) is None


def test_self_data_and_train_suite(tmp_path):
    root, cfgp = make_root(tmp_path)
    c = ["--config", str(cfgp)]
    tasks = list(read_jsonl(root / "tasks/eval.jsonl"))
    write_jsonl(root / "tasks/train_eval.jsonl", tasks)
    d = root / "runs/train/m/base"
    write_jsonl(d / "greedy.jsonl", [])
    # p0: two distinct correct programs (max x3, sort x1); p1: one; p2: none; p3: one
    texts = {tasks[0]["task_id"]: [fence(WAYS["max"])] * 3 + [fence(WAYS["sort"]), fence(WRONG)],
             tasks[1]["task_id"]: [fence(WAYS["loop"])] + [fence(WRONG)] * 4,
             tasks[2]["task_id"]: [fence(WRONG)] * 5,
             tasks[3]["task_id"]: [fence(WAYS["while"])] * 5}
    write_jsonl(d / "samples.jsonl.gz", [{"task_id": k, "texts": v} for k, v in texts.items()])
    cli.main(["judge", "--suite", "train", "--model", "m", *c])
    cli.main(["metrics", "--suite", "train", "--model", "m", *c])
    assert 0 < read_json(d / "metrics.json")["success"] < 1

    cli.main(["self-data", "--model", "m", "--data", "self1", *c])
    rows = list(read_jsonl(root / "tasks/sft_self1.jsonl"))
    assert len(rows) == 12  # 4 per solved problem (3 solved), filled by cycling
    assert {r["task_id"] for r in rows} == {tasks[i]["task_id"] for i in (0, 1, 3)}
    assert all(r["response"].startswith("```python\n") and "Print the maximum." in r["messages"][0]["content"] for r in rows)
    p0 = [r["response"] for r in rows if r["task_id"] == tasks[0]["task_id"]]
    assert len(p0) == 4 and len(set(p0)) == 2  # both distinct programs, repeated

    cli.main(["self-data", "--model", "m", "--data", "self1top", "--top-only", *c])
    p0 = {r["response"] for r in read_jsonl(root / "tasks/sft_self1top.jsonl") if r["task_id"] == tasks[0]["task_id"]}
    assert p0 == {prompts.response(tasks[0], WAYS["max"])}

    # same size as H-wide when that file exists
    write_jsonl(root / "tasks/sft_hwide.jsonl", [{"task_id": "x"}] * 7)
    cli.main(["self-data", "--model", "m", "--data", "self1", *c])
    assert len(list(read_jsonl(root / "tasks/sft_self1.jsonl"))) == 7


def test_prefix_control_end_to_end(tmp_path):
    root, cfgp = make_root(tmp_path)
    c = ["--config", str(cfgp)]
    cli.main(["shared-bans", *c])
    rows = list(read_jsonl(root / "tasks/ctl-prefix.jsonl"))
    # max() is banned; the most common human route without it is sorting
    assert len(rows) == 4 and all(r["ban"]["feature"] == "c:maxmin" and r["ban"]["silent"] for r in rows)
    assert rows[0]["prefix"] == "input()\na=list(map(int,input().split()))"
    d = root / "runs/ctl-prefix/m/base"
    cont = ["a.sort()\nprint(a[-1])\n```\nDone.", "print(max(a))\n", "print(0)\n", "a.sort()\nprint(a[-1])"]
    write_jsonl(d / "greedy.jsonl", [{"task_id": r["task_id"], "text": cont[0], "token_ids": [1]} for r in rows])
    write_jsonl(d / "samples.jsonl.gz", [{"task_id": r["task_id"], "texts": cont} for r in rows])
    cli.main(["judge", "--suite", "ctl-prefix", "--model", "m", *c])
    cli.main(["metrics", "--suite", "ctl-prefix", "--model", "m", *c])
    m = read_json(d / "metrics.json")
    assert (m["success"], m["violated"], m["complied_failed"]) == (0.5, 0.25, 0.25)
    assert all(j["greedy_pass"] for j in read_jsonl(d / "judged.jsonl.gz"))
