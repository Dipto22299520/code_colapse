"""Save residual-stream activations at the last prompt token, every layer (GPU step).

The prompt is exactly the one the sampler used for that model key (chat template for instruct
models, completion prompt for the keys listed under `completion` in the config), built with
collapse.prompts.prompt_ids. Forward hooks record, at the last prompt token:

  index 0      output of the token embedding
  index i >= 1 output of decoder block i (the residual stream after block i, before the final norm)

Storage: <out>/shard_00000.npz ... each with `acts` float16 [n_tasks, n_layers + 1, d_model],
`task_ids` and `n_prompt_tokens`. A shard is written to a temp name and renamed, so a dropped
session resumes from the last finished shard. meta.json records the model, prompt style, hook
points, token position, seed, and how many values overflowed float16.

  python -m analysis.mech.activations --root <COLLAPSE_ROOT> --model qwen      # instruct
  python -m analysis.mech.activations --root <COLLAPSE_ROOT> --model qwen-pt   # pretrained
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np

from collapse import config, prompts
from collapse.io import read_jsonl

from .common import SEED, log_run, set_seed

TOKEN_POSITION = "last prompt token"
HOOKS = "0 = token embedding output; i >= 1 = output of decoder block i (pre final norm)"
FP16_MAX = 65504.0


def decoder_blocks(model) -> list:
    """The decoder blocks of a Hugging Face causal LM (Qwen2, Llama, DeepSeek, GPT-2 style)."""
    for path in ("model.layers", "model.model.layers", "transformer.h", "gpt_neox.layers"):
        obj = model
        try:
            for p in path.split("."):
                obj = getattr(obj, p)
            return list(obj)
        except AttributeError:
            continue
    raise ValueError(f"cannot find the decoder blocks of {type(model).__name__}")


class ResidualRecorder:
    """Forward hooks that keep one position of the embedding output and of every block output."""

    def __init__(self, model, position: int = -1):
        self.modules = [model.get_input_embeddings()] + decoder_blocks(model)
        self.position = position
        self.values: list = [None] * len(self.modules)
        self._handles = []

    def _hook(self, i):
        def f(_module, _inp, out):
            h = out[0] if isinstance(out, tuple) else out
            self.values[i] = h[0, self.position].detach().float().cpu()
        return f

    def __enter__(self):
        self._handles = [m.register_forward_hook(self._hook(i)) for i, m in enumerate(self.modules)]
        return self

    def __exit__(self, *exc):
        for h in self._handles:
            h.remove()
        self._handles = []

    def stacked(self) -> np.ndarray:
        import torch

        return torch.stack(self.values).numpy()  # [n_layers + 1, d]


def done_ids(out: Path) -> set[str]:
    ids = set()
    for p in sorted(out.glob("shard_*.npz")):
        with np.load(p) as z:
            ids |= set(z["task_ids"].tolist())
    return ids


def load(out: Path) -> tuple[list[str], np.ndarray, dict]:
    """(task_ids, acts float16 [n, n_layers + 1, d], meta), sorted by task id."""
    ids, arrs = [], []
    for p in sorted(Path(out).glob("shard_*.npz")):
        with np.load(p) as z:
            ids += z["task_ids"].tolist()
            arrs.append(z["acts"])
    if not arrs:
        raise FileNotFoundError(f"no activation shards in {out}")
    acts = np.concatenate(arrs)
    order = np.argsort(ids)
    meta = json.loads((Path(out) / "meta.json").read_text())
    return [ids[i] for i in order], acts[order], meta


def _write_shard(out: Path, k: int, ids, acts, ntok):
    tmp = out / f"shard_{k:05d}.tmp.npz"
    a = np.clip(np.stack(acts), -FP16_MAX, FP16_MAX).astype(np.float16)  # overflow is counted in meta.json
    np.savez(tmp, task_ids=np.array(ids), acts=a, n_prompt_tokens=np.array(ntok))
    os.replace(tmp, out / f"shard_{k:05d}.npz")


def run(tasks: list[dict], weights: str, style: str, out: Path, *, dtype: str = "float32",
        shard: int = 50, seed: int = SEED, model_key: str = "", ckpt: str = "base") -> dict:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    set_seed(seed)
    out.mkdir(parents=True, exist_ok=True)
    done = done_ids(out)
    todo = [t for t in tasks if t["task_id"] not in done]
    meta_path = out / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    if meta and (meta.get("weights") != weights or meta.get("style") != style):
        raise SystemExit(f"{out} holds activations of {meta.get('weights')} ({meta.get('style')}); "
                         f"refusing to mix in {weights} ({style})")
    if not todo:
        print(f"{out}: all {len(tasks)} tasks done")
        return meta
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(weights)
    model = AutoModelForCausalLM.from_pretrained(weights, torch_dtype=getattr(torch, dtype)).to(dev).eval()
    n_layers = len(decoder_blocks(model))
    k = len(list(out.glob("shard_*.npz")))
    buf_ids, buf_acts, buf_ntok = [], [], []
    examples = meta.get("last_token_examples", [])
    overflow, max_abs = meta.get("n_overflow_fp16", 0), meta.get("max_abs", 0.0)
    try:
        from tqdm import tqdm
    except ImportError:
        tqdm = lambda x, **_: x  # noqa: E731
    with ResidualRecorder(model) as rec, torch.no_grad():
        for t in tqdm(todo, desc=f"acts {model_key}/{ckpt}"):
            ids = prompts.prompt_ids(tok, t, style)
            model(input_ids=torch.tensor([ids], device=dev), use_cache=False)
            a = rec.stacked()
            overflow += int((np.abs(a) > FP16_MAX).sum())
            max_abs = max(max_abs, float(np.abs(a).max()))
            if len(examples) < 3:
                examples.append({"task_id": t["task_id"], "n_prompt_tokens": len(ids),
                                 "last_token": tok.decode(ids[-1:]), "prompt_tail": tok.decode(ids[-12:])})
            buf_ids.append(t["task_id"])
            buf_acts.append(a)
            buf_ntok.append(len(ids))
            if len(buf_ids) == shard:
                _write_shard(out, k, buf_ids, buf_acts, buf_ntok)
                k, buf_ids, buf_acts, buf_ntok = k + 1, [], [], []
        if buf_ids:
            _write_shard(out, k, buf_ids, buf_acts, buf_ntok)
    meta = {"model": model_key, "ckpt": ckpt, "weights": weights, "style": style, "n_layers": n_layers,
            "n_points": n_layers + 1, "d_model": int(a.shape[-1]), "hooks": HOOKS, "token_position": TOKEN_POSITION,
            "run_dtype": dtype, "store_dtype": "float16", "seed": seed, "n_overflow_fp16": overflow,
            "max_abs": max_abs, "last_token_examples": examples,
            "torch": torch.__version__, "transformers": __import__("transformers").__version__}
    meta_path.write_text(json.dumps(meta, indent=1))
    if overflow:
        print(f"WARNING: {overflow} values exceed the float16 range (max |x| = {max_abs:.0f}); stored clipped to ±65504")
    log_run(out, "activations", seed=seed, layers=list(range(n_layers + 1)), token_position=TOKEN_POSITION,
            model=model_key, ckpt=ckpt, weights=weights, style=style, n_new=len(todo), n_overflow_fp16=overflow)
    print(f"{out}: {len(done) + len(todo)} tasks, {n_layers + 1} points x {meta['d_model']} dims")
    return meta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, type=Path, help="COLLAPSE_ROOT (has tasks/)")
    ap.add_argument("--model", required=True, help="model key from the config, e.g. qwen or qwen-pt")
    ap.add_argument("--ckpt", default="base", help="base, or a checkpoint name under ckpt_root/py/<model>")
    ap.add_argument("--weights", default=None, help="override the weights (hub id or directory)")
    ap.add_argument("--tasks", default="eval.jsonl", help="task file under <root>/tasks")
    ap.add_argument("--out", type=Path, default=None, help="default <root>/analysis/mech/acts/<model>/<ckpt>")
    ap.add_argument("--config", default=None)
    ap.add_argument("--dtype", default="float32", choices=["float32", "bfloat16"])
    ap.add_argument("--shard", type=int, default=50)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args(argv)
    cfg = config.load(a.config)
    cfg["root"] = str(a.root)
    weights = a.weights or config.Paths(cfg).weights(cfg, "py", a.model, a.ckpt)
    tasks = list(read_jsonl(a.root / "tasks" / a.tasks))[: a.limit]
    out = a.out or a.root / "analysis" / "mech" / "acts" / a.model / a.ckpt
    run(tasks, weights, config.style(cfg, a.model), out, dtype=a.dtype, shard=a.shard, seed=a.seed,
        model_key=a.model, ckpt=a.ckpt)


if __name__ == "__main__":
    main()
