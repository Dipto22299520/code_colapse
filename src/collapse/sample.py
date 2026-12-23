"""Generate completions for one (suite, model, checkpoint).

Writes, under the run directory,
  greedy.jsonl       {task_id, text, token_ids}           temperature 0, one per task
  samples.jsonl.gz   {task_id, texts: [n strings]}        temperature cfg.sampling.temperature

Both are appended in chunks of tasks, so a disconnected Colab session resumes where it
stopped. Tasks already present are skipped.
"""
from __future__ import annotations

import time
from pathlib import Path

from tqdm import tqdm

from . import prompts
from .io import append_jsonl, done_ids, write_json


class Generator:
    """Thin wrapper over vLLM (default) or HF transformers (fallback, slow)."""

    def __init__(self, weights: str, cfg, style: str = "chat"):
        self.S = cfg.sampling
        self.style = style
        self.backend = self.S.backend
        if self.backend == "vllm":
            from vllm import LLM

            self.llm = LLM(model=weights, dtype="auto" if "awq" in weights.lower() else "bfloat16", seed=self.S.seed,
                           max_model_len=self.S.max_model_len, gpu_memory_utilization=0.88,
                           enable_prefix_caching=True, max_num_seqs=self.S.get("max_num_seqs", 256))
            # vLLM's own detokenizer garbles byte-level BPE (DeepSeek, Llama) under
            # transformers 5 (raw 'Ġ'/'Ċ' symbols). Use the HF tokenizer for both directions.
            from transformers import AutoTokenizer
            self.tok = AutoTokenizer.from_pretrained(weights)
            self.dec = self.tok
        else:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer

            self.tok = AutoTokenizer.from_pretrained(weights)
            self.tok.padding_side = "left"
            if self.tok.pad_token is None:
                self.tok.pad_token = self.tok.eos_token
            self.model = AutoModelForCausalLM.from_pretrained(
                weights, torch_dtype=torch.bfloat16 if torch.cuda.is_available() else torch.float32,
            ).to("cuda" if torch.cuda.is_available() else "cpu").eval()

    def generate(self, tasks: list[dict], n: int, temperature: float) -> list[list[tuple[str, list[int]]]]:
        # Token ids, not text: the chat templates already contain BOS, and vLLM would add
        # a second one to a text prompt.
        ids = [prompts.prompt_ids(self.tok, t, self.style) for t in tasks]
        fenced = [prompts.continues(t, self.style) for t in tasks]
        outs = self._generate(ids, n, temperature, stop=["```"] if fenced and all(fenced) else None)
        return [[(prompts.cut(txt) if f else txt, tok_ids) for txt, tok_ids in o] for o, f in zip(outs, fenced)]

    def _generate(self, ids, n, temperature, stop):
        if self.backend == "vllm":
            from vllm import SamplingParams

            sp = SamplingParams(n=n, temperature=temperature, top_p=self.S.top_p if temperature > 0 else 1.0,
                                max_tokens=self.S.max_tokens, stop=stop)
            outs = self.llm.generate([{"prompt_token_ids": i} for i in ids], sp, use_tqdm=False)
            return [[(self.dec.decode(list(o.token_ids), skip_special_tokens=True), list(o.token_ids))
                     for o in r.outputs] for r in outs]
        return [self._hf(i, n, temperature) for i in ids]

    def _hf(self, ids: list[int], n: int, temperature: float):
        import torch

        enc = {"input_ids": torch.tensor([ids], device=self.model.device)}
        enc["attention_mask"] = torch.ones_like(enc["input_ids"])
        res = []
        for start in range(0, n, self.S.hf_batch):
            k = min(self.S.hf_batch, n - start)
            kw = dict(do_sample=True, temperature=temperature, top_p=self.S.top_p) if temperature > 0 else dict(do_sample=False)
            with torch.no_grad():
                out = self.model.generate(**enc, max_new_tokens=self.S.max_tokens, num_return_sequences=k,
                                          pad_token_id=self.tok.pad_token_id, **kw)
            for row in out[:, enc["input_ids"].shape[1]:]:
                ids = [int(i) for i in row if i != self.tok.pad_token_id]
                if self.tok.eos_token_id in ids:
                    ids = ids[: ids.index(self.tok.eos_token_id)]
                res.append((self.tok.decode(ids, skip_special_tokens=True), ids))
        return res


def run(tasks: list[dict], weights: str, run_dir: Path, cfg, n: int | None = None, greedy: bool = True,
        style: str = "chat") -> None:
    S = cfg.sampling
    n = n or S.n
    run_dir.mkdir(parents=True, exist_ok=True)
    g_path, s_path = run_dir / "greedy.jsonl", run_dir / "samples.jsonl.gz"
    todo_g = [t for t in tasks if t["task_id"] not in done_ids(g_path)] if greedy else []
    todo_s = [t for t in tasks if t["task_id"] not in done_ids(s_path)]
    if not todo_g and not todo_s:
        print(f"{run_dir}: nothing to do")
        return
    gen = Generator(weights, cfg, style)
    t0 = time.time()
    for i in tqdm(range(0, len(todo_g), S.chunk_tasks * 4), desc="greedy"):
        chunk = todo_g[i:i + S.chunk_tasks * 4]
        outs = gen.generate(chunk, 1, 0.0)
        append_jsonl(g_path, ({"task_id": t["task_id"], "text": o[0][0], "token_ids": o[0][1]}
                              for t, o in zip(chunk, outs)))
    for i in tqdm(range(0, len(todo_s), S.chunk_tasks), desc=f"sample n={n}"):
        chunk = todo_s[i:i + S.chunk_tasks]
        outs = gen.generate(chunk, n, S.temperature)
        append_jsonl(s_path, ({"task_id": t["task_id"], "texts": [x[0] for x in o]} for t, o in zip(chunk, outs)))
    write_json(run_dir / "sample_info.json", {
        "weights": weights, "style": style, "n": n, "temperature": S.temperature, "top_p": S.top_p,
        "max_tokens": S.max_tokens, "backend": S.backend, "seconds": round(time.time() - t0)})
