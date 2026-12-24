"""Sampling with the attention to the ban sentence turned up. No training: the weights are the
released ones.

In every layer and head, the attention that later tokens (the rest of the prompt and the program
being written) pay to the tokens of the sentence "Constraint: ..." gets its odds multiplied by k,
by adding log k to those attention scores before the softmax. k = 1 changes nothing and is the
baseline of this sampler. Runs are stored as checkpoint "boost-<k>" of the model, e.g.
runs/sban/qwen/boost-16, with the same files as any other run, so judging and metrics are unchanged.

Sampling is plain temperature sampling (top_p must be 1), one problem at a time: the prompt is run
once and its cache shared by the n samples.
"""
from __future__ import annotations

import math
import time
from pathlib import Path

from tqdm import tqdm

from . import prompts
from .io import append_jsonl, done_ids, write_json


def factor(ckpt: str) -> float:
    """'boost-16' -> 16.0"""
    k = float(ckpt.split("-", 1)[1])
    if not k > 0:
        raise ValueError(ckpt)
    return k


def sentence_span(tok, task: dict, style: str) -> tuple[list[int], tuple[int, int]]:
    """Prompt token ids and the token range [a, b) of the constraint sentence."""
    ban = task.get("ban")
    if not ban or ban.get("silent") or ban.get("place"):
        raise ValueError(f"{task.get('task_id')}: the boost needs a ban stated in the original wording")
    text = prompts.prompt_text(tok, task, style)
    enc = tok(text, add_special_tokens=style == "completion", return_offsets_mapping=True)
    sent = "Constraint: " + ban["phrase"]
    if text.count(sent) != 1:
        raise ValueError(f"{task.get('task_id')}: constraint sentence found {text.count(sent)} times")
    a = text.index(sent)
    hit = [i for i, (x, y) in enumerate(enc["offset_mapping"]) if y > a and x < a + len(sent)]
    return enc["input_ids"], (hit[0], hit[-1] + 1)


class Booster:
    def __init__(self, model, eos: set[int]):
        import torch

        self.torch, self.model, self.eos = torch, model, sorted(eos)
        self.dev = next(model.parameters()).device
        self.dtype = next(model.parameters()).dtype
        self.mask = None
        for block in model.model.layers:
            block.self_attn.register_forward_pre_hook(self._hook, with_kwargs=True)

    def _hook(self, _module, args, kwargs):
        if self.mask is not None:
            kwargs["attention_mask"] = self.mask
        return args, kwargs

    def generate(self, ids: list[int], span: tuple[int, int], k: float, n: int, temperature: float,
                 max_tokens: int, seed: int = 0) -> list[list[int]]:
        """n continuations of `ids` (without the end token). temperature 0 = greedy."""
        torch = self.torch
        a, b = span
        T, bias = len(ids), math.log(k)
        gen = torch.Generator(device=self.dev).manual_seed(seed)
        m = torch.triu(torch.full((T, T), torch.finfo(self.dtype).min, dtype=self.dtype, device=self.dev), 1)
        m[b:, a:b] += bias
        row = torch.zeros((1, 1, 1, T), dtype=self.dtype, device=self.dev)
        row[..., a:b] = bias
        eos = torch.tensor(self.eos, device=self.dev)
        try:
            with torch.no_grad():
                self.mask = m[None, None]
                out = self.model.model(input_ids=torch.tensor([ids], device=self.dev), use_cache=True)
                cache, h = out.past_key_values, out.last_hidden_state[:, -1]
                if n > 1:
                    cache.batch_repeat_interleave(n)
                    h = h.expand(n, -1)
                toks, done = [], torch.zeros(n, dtype=torch.bool, device=self.dev)
                for _ in range(max_tokens):
                    logits = self.model.lm_head(h).float()
                    if temperature > 0:
                        nxt = torch.multinomial((logits / temperature).softmax(-1), 1, generator=gen)[:, 0]
                    else:
                        nxt = logits.argmax(-1)
                    toks.append(nxt)
                    done |= torch.isin(nxt, eos)
                    if bool(done.all()):
                        break
                    row = torch.nn.functional.pad(row, (0, 1))
                    self.mask = row
                    out = self.model.model(input_ids=nxt[:, None], past_key_values=cache, use_cache=True)
                    cache, h = out.past_key_values, out.last_hidden_state[:, -1]
        finally:
            self.mask = None
        res = []
        for r in torch.stack(toks, 1).tolist():
            cut = next((i for i, t in enumerate(r) if t in self.eos), len(r))
            res.append(r[:cut])
        return res


def run(tasks: list[dict], weights: str, run_dir: Path, cfg, k: float, n: int, style: str = "chat") -> None:
    import zlib

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    S = cfg.sampling
    if S.top_p != 1.0:
        raise SystemExit("the boost sampler supports top_p = 1 only")
    run_dir.mkdir(parents=True, exist_ok=True)
    g_path, s_path = run_dir / "greedy.jsonl", run_dir / "samples.jsonl.gz"
    done_g, done_s = done_ids(g_path), done_ids(s_path)
    todo = [t for t in tasks if t["task_id"] not in done_g or t["task_id"] not in done_s]
    if not todo:
        print(f"{run_dir}: nothing to do")
    else:
        cuda = torch.cuda.is_available()
        tok = AutoTokenizer.from_pretrained(weights)
        model = AutoModelForCausalLM.from_pretrained(
            weights, torch_dtype=torch.bfloat16 if cuda else torch.float32).to("cuda" if cuda else "cpu").eval()
        e = model.generation_config.eos_token_id
        eos = set(e if isinstance(e, list) else [e]) | {tok.eos_token_id}
        B = Booster(model, {x for x in eos if x is not None})
        t0 = time.time()
        for t in tqdm(todo, desc=f"boost x{k:g}, n={n}"):
            ids, span = sentence_span(tok, t, style)
            if len(ids) + S.max_tokens > S.max_model_len:
                raise SystemExit(f"{t['task_id']}: prompt too long")
            fenced = prompts.continues(t, style)
            text = lambda r: (prompts.cut if fenced else str)(tok.decode(r, skip_special_tokens=True))  # noqa: E731
            if t["task_id"] not in done_g:
                g = B.generate(ids, span, k, 1, 0.0, S.max_tokens)[0]
                append_jsonl(g_path, [{"task_id": t["task_id"], "text": text(g), "token_ids": g}])
            if t["task_id"] not in done_s:
                seed = zlib.crc32(f"{S.seed}:{t['task_id']}".encode())
                rows = B.generate(ids, span, k, n, S.temperature, S.max_tokens, seed)
                append_jsonl(s_path, [{"task_id": t["task_id"], "texts": [text(r) for r in rows]}])
        print(f"{run_dir}: {round(time.time() - t0)} s")
    write_json(run_dir / "sample_info.json", {
        "weights": weights, "style": style, "n": n, "temperature": S.temperature, "top_p": S.top_p,
        "max_tokens": S.max_tokens, "backend": "hf-boost", "boost": k,
        "boost_scope": "all layers and heads; from every token after the constraint sentence"})
