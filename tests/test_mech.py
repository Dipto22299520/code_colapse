"""Plan v2 piece 6 pilot (analysis/mech, outside the package): probes and labels on CPU,
activation saving on a tiny random model when torch is installed."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analysis.mech import labels, probes  # noqa: E402
from collapse import cli  # noqa: E402
from collapse.io import read_jsonl  # noqa: E402
from test_pipeline import make_root  # noqa: E402


def test_probe_finds_planted_layer():
    rng = np.random.default_rng(0)
    n, layers, d = 120, 4, 40
    y = rng.permutation(np.r_[np.zeros(60), np.ones(60)])
    X = rng.normal(size=(n, layers, d))
    X[:, 2, :5] += 1.5 * y[:, None]  # signal only in layer 2
    res = [probes.probe(X[:, k], y, shuffles=30, seed=0) for k in range(layers)]
    assert res[2]["auc"] > 0.9 and res[2]["p_auc"] < 0.05
    assert all(abs(r["auc"] - 0.5) < 0.2 for k, r in enumerate(res) if k != 2)
    assert all(abs(r["shuf_auc_mean"] - 0.5) < 0.1 for r in res)
    again = probes.probe(X[:, 2], y, shuffles=30, seed=0)
    assert np.array_equal(again.pop("_shuf_aucs"), res[2]["_shuf_aucs"])
    assert again == {k: v for k, v in res[2].items() if k != "_shuf_aucs"}  # fixed seed: identical numbers


def test_probe_null_is_calibrated():
    """Without signal, real and shuffled AUCs both centre on 0.5 (the null is not biased low)."""
    real, shuf = [], []
    for s in range(12):
        rng = np.random.default_rng(100 + s)
        y = rng.permutation(np.r_[np.zeros(55), np.ones(25)])
        r = probes.probe(rng.normal(size=(80, 20)), y, shuffles=10, seed=s)
        real.append(r["auc"])
        shuf.append(r["shuf_auc_mean"])
    assert abs(np.mean(real) - 0.5) < 0.05 and abs(np.mean(shuf) - 0.5) < 0.03


def test_auc_and_folds():
    y = np.array([0, 0, 1, 1])
    assert probes.auc(y, np.array([0.1, 0.4, 0.35, 0.8])) == 0.75
    assert probes.auc(y, np.array([0.5, 0.5, 0.5, 0.5])) == 0.5
    f = probes.folds(np.r_[np.zeros(10), np.ones(5)], 5, 0)
    assert all(((f == i) & (np.r_[np.zeros(10), np.ones(5)] == 1)).sum() == 1 for i in range(5))


def test_labels(tmp_path):
    root, cfgp = make_root(tmp_path, n=48)
    c = ["--config", str(cfgp)]
    for ck in ("base", "step-000010"):
        cli.main(["judge", "--model", "m", "--ckpt", ck, *c])
    # A = base (four routes), B = tuned (max() only)
    labels.main(["--root", str(root), "--a", "m/base", "--b", "m/step-000010", "--config", str(cfgp)])
    out = root / "analysis/mech/labels_m_base__m_step-000010.jsonl"
    rows = list(read_jsonl(out))
    assert len(rows) == 4
    for r in rows:
        T = r["targets"]
        assert T["a_only:c:sort"] == 1          # A sorts, B never does
        assert T["a_only:c:maxmin"] is None     # B uses max(): not an A-only target
        assert T["b_use:c:maxmin"] == 1 and T["b_use:c:sort"] == 0
        assert T["a_only_cluster"] == 1         # A reaches human clusters B never does
        assert T["a_only_any"] == 1
        assert set(r["clusters_b"]) == {"0"}    # B: only the largest human cluster (max); JSON keys are strings
    log = [json.loads(x) for x in (out.parent / "runs_log.jsonl").read_text().splitlines()]
    assert log[-1]["step"] == "labels" and log[-1]["seed"] == 0 and "steering_strength" in log[-1]


def _tiny(tmp_path_factory):
    torch = pytest.importorskip("torch")
    transformers = pytest.importorskip("transformers")
    try:
        tok = transformers.AutoTokenizer.from_pretrained("Qwen/Qwen2.5-Coder-1.5B-Instruct")
    except Exception as e:  # offline
        pytest.skip(f"tokenizer unavailable: {e}")
    cfg = transformers.Qwen2Config(vocab_size=len(tok), hidden_size=32, intermediate_size=64,
                                   num_hidden_layers=3, num_attention_heads=4, num_key_value_heads=2,
                                   max_position_embeddings=4096, tie_word_embeddings=True)
    torch.manual_seed(0)
    d = tmp_path_factory.mktemp("tinymech")
    transformers.Qwen2ForCausalLM(cfg).save_pretrained(d)
    tok.save_pretrained(d)
    return str(d)


def test_activations_resume_and_hooks(tmp_path, tmp_path_factory):
    tiny = _tiny(tmp_path_factory)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    from analysis.mech import activations
    from collapse import prompts

    tasks = [{"task_id": f"p{i:05d}", "kind": "py", "statement": f"Echo the number. ({i})"} for i in range(5)]
    out = tmp_path / "acts"
    activations.run(tasks[:3], tiny, "chat", out, shard=2, model_key="tiny")
    assert sorted(p.name for p in out.glob("shard_*.npz")) == ["shard_00000.npz", "shard_00001.npz"]
    activations.run(tasks, tiny, "chat", out, shard=2, model_key="tiny")  # resumes: 2 new tasks
    ids, acts, meta = activations.load(out)
    assert ids == [t["task_id"] for t in tasks] and acts.dtype == np.float16 and acts.shape == (5, 4, 32)
    assert meta["n_points"] == 4 and meta["token_position"] == "last prompt token" and meta["seed"] == 0
    log = [json.loads(x) for x in (out / "runs_log.jsonl").read_text().splitlines()]
    assert len(log) == 2 and log[-1]["layers"] == [0, 1, 2, 3] and log[-1]["steering_strength"] is None

    # hooks agree with the model's own hidden states (all but the last, which HF returns after the final norm)
    tok = AutoTokenizer.from_pretrained(tiny)
    model = AutoModelForCausalLM.from_pretrained(tiny, torch_dtype=torch.float32).eval()
    ids0 = prompts.prompt_ids(tok, tasks[4], "chat")
    with torch.no_grad():
        hs = model(input_ids=torch.tensor([ids0]), output_hidden_states=True).hidden_states
    ref = np.stack([h[0, -1].numpy() for h in hs[:-1]])
    assert np.allclose(acts[4, :-1].astype(np.float32), ref, atol=2e-3)

    activations.run(tasks, tiny, "chat", out, shard=2, model_key="tiny")  # nothing to do
    with pytest.raises(SystemExit):
        activations.run(tasks + [{"task_id": "p9", "kind": "py", "statement": "x"}], tiny, "completion", out)
