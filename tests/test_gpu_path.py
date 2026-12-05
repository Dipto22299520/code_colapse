"""SFT, interpolation, HF sampling and scoring on a tiny random Qwen2 model (CPU is fine).

Skipped unless torch + transformers are installed and the Qwen tokenizer can be fetched.
Run before spending GPU hours: `pytest tests/test_gpu_path.py`.
"""
import pytest
import yaml

torch = pytest.importorskip("torch")
transformers = pytest.importorskip("transformers")

from collapse import cli  # noqa: E402
from collapse.io import read_json, read_jsonl, write_jsonl  # noqa: E402

TOKENIZER = "Qwen/Qwen2.5-Coder-1.5B-Instruct"


@pytest.fixture(scope="module")
def tiny_model(tmp_path_factory):
    try:
        tok = transformers.AutoTokenizer.from_pretrained(TOKENIZER)
    except Exception as e:  # offline
        pytest.skip(f"tokenizer unavailable: {e}")
    cfg = transformers.Qwen2Config(vocab_size=len(tok), hidden_size=32, intermediate_size=64,
                                   num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2,
                                   max_position_embeddings=4096, tie_word_embeddings=True)
    torch.manual_seed(0)
    model = transformers.Qwen2ForCausalLM(cfg)
    d = tmp_path_factory.mktemp("tiny")
    model.save_pretrained(d)
    tok.save_pretrained(d)
    return str(d)


def test_gpu_steps(tmp_path, tiny_model):
    root = tmp_path / "w"
    tests = [{"input": "1\n", "output": "1\n"}, {"input": "2\n", "output": "2\n"}]
    tasks = [{"task_id": f"p{i:05d}", "kind": "py", "statement": f"Echo the number. ({i})", "tests": tests}
             for i in range(3)]
    write_jsonl(root / "tasks/eval.jsonl", tasks)
    write_jsonl(root / "tasks/humans.jsonl.gz", [{"task_id": t["task_id"], "solutions": [
        {"sid": f"s{j}", "user": f"u{j}", "code": "print(input())"} for j in range(5)]} for t in tasks])
    from collapse import prompts

    write_jsonl(root / "tasks/sft_train.jsonl", [
        {"task_id": "t", "messages": prompts.messages({"statement": "Echo."}),
         "response": prompts.response({}, "print(input())")}] * 16)
    cfgp = tmp_path / "c.yaml"
    cfgp.write_text(yaml.safe_dump({
        "root": str(root), "models": {"tiny": tiny_model, "tinyc": tiny_model}, "completion": ["tinyc"],
        "sampling": {"backend": "hf", "n": 4, "max_tokens": 16, "hf_batch": 4},
        "sft": {"epochs": 1, "batch_size": 2, "grad_accum": 2, "lr": 1e-3, "checkpoint_fracs": [0.5, 1.0]},
        "interpolate": {"alphas": [0.5]},
        "score": {"samples_per_task": 2, "batch_size": 2},
        "diversity": {"m": 1, "reps": 1}}))
    c = ["--model", "tiny", "--config", str(cfgp)]

    cli.main(["sft", *c])
    ck = root / "ckpt/py/tiny"
    steps = sorted(p.name for p in ck.glob("step-*"))
    assert steps == ["step-000002", "step-000004"] and all((ck / s / "DONE").exists() for s in steps)
    assert not (ck / "_resume").exists()
    cli.main(["sft", *c])  # already finished: no-op

    cli.main(["interpolate", *c])
    assert (ck / "interp-0.50" / "DONE").exists()

    for spec in ("base", "last", "interp"):
        for stage in ("sample", "judge", "score", "metrics"):
            cli.main([stage, "--ckpt", spec, *c])
    for name in ("base", "step-000004", "interp-0.50"):
        run = root / "runs/py/tiny" / name
        assert len(list(read_jsonl(run / "samples.jsonl.gz"))) == 3
        g = next(read_jsonl(run / "greedy.jsonl"))
        assert isinstance(g["token_ids"], list) and g["token_ids"]
        s = next(read_jsonl(run / "scores.jsonl.gz"))
        assert len(s["greedy"]["lp"]) == 10 and s["seqs"][0]["ntok"] == len(s["seqs"][0]["ent"])
        m = read_json(run / "metrics.json")
        assert "ece_tok" in m and "entropy" in m

    # ---- plan v2: tuning regimes, --data / --init, narrow-to-wide interpolation
    cfg_only = ["--config", str(cfgp)]
    write_jsonl(root / "tasks/sft_hnarrow.jsonl", list(read_jsonl(root / "tasks/sft_train.jsonl")))
    cli.main(["sft", "--model", "tiny.hnarrow", "--data", "hnarrow", *cfg_only])
    assert (root / "ckpt/py/tiny.hnarrow/step-000004/DONE").exists()
    cli.main(["sft", "--model", "tiny.self2", "--data", "hnarrow", "--init", "tiny.hnarrow", *cfg_only])
    meta = read_json(root / "ckpt/py/tiny.self2/step-000004/train_meta.json")
    assert meta["base"].endswith("tiny.hnarrow/step-000004")
    cli.main(["interpolate", "--model", "tiny.hnarrow", "--init", "tiny", *cfg_only])
    assert (root / "ckpt/py/tiny.hnarrow/interp-0.50/DONE").exists()
    cli.main(["sample", "--model", "tiny.hnarrow", "--ckpt", "last", *cfg_only])
    assert len(list(read_jsonl(root / "runs/py/tiny.hnarrow/step-000004/samples.jsonl.gz"))) == 3

    # ---- plan v2: completion prompt (pretrained models and the instruct control)
    for stage in ("sample", "judge", "score", "metrics"):
        cli.main([stage, "--model", "tinyc", *cfg_only])
    run = root / "runs/py/tinyc/base"
    assert read_json(run / "sample_info.json")["style"] == "completion"
    assert all("```" not in x for r in read_jsonl(run / "samples.jsonl.gz") for x in r["texts"])
    assert "ece_tok" in read_json(run / "metrics.json")

    # ---- plan v2: prefix-start control
    write_jsonl(root / "tasks/ctl-prefix.jsonl", [t | {"prefix": "x = input()", "ban": {
        "feature": "c:sort", "phrase": "Do not sort.", "tier": "approach", "silent": True}} for t in tasks])
    for stage in ("sample", "judge", "metrics"):
        cli.main([stage, "--suite", "ctl-prefix", *c])
    run = root / "runs/ctl-prefix/tiny/base"
    assert len(list(read_jsonl(run / "judged.jsonl.gz"))) == 3
    assert all("```" not in x for r in read_jsonl(run / "samples.jsonl.gz") for x in r["texts"])
