"""Teacher-forced scoring with HF transformers (GPU): confidence and per-token entropy.

For each task, the greedy completion (exact generated token ids) and the first
`score.samples_per_task` sampled completions (re-tokenized) are scored. Writes
scores.jsonl.gz:
  {task_id,
   greedy:  {ntok, lp: [sum log-prob of the tokens with logits / T, for T in temps]},
   seqs:    [{kind: greedy|sample, idx, ntok, ent: [full-vocab entropy per position, T=1]}]}
"""
from __future__ import annotations

from pathlib import Path

from tqdm import tqdm

from . import prompts
from .io import append_jsonl, done_ids, read_jsonl


def run(tasks: list[dict], weights: str, run_dir: Path, cfg, style: str = "chat") -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    C = cfg.score
    out = run_dir / "scores.jsonl.gz"
    done = done_ids(out)
    greedy = {r["task_id"]: r for r in read_jsonl(run_dir / "greedy.jsonl")}
    samples = {r["task_id"]: r["texts"] for r in read_jsonl(run_dir / "samples.jsonl.gz")}
    todo = [t for t in tasks if t["task_id"] in greedy and t["task_id"] not in done]
    if not todo:
        print(f"{run_dir}: scores complete")
        return
    tok = AutoTokenizer.from_pretrained(weights)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = AutoModelForCausalLM.from_pretrained(
        weights, torch_dtype=torch.bfloat16 if dev == "cuda" else torch.float32).to(dev).eval()
    temps = torch.tensor(C.temperatures, device=dev, dtype=torch.float32)
    max_len = cfg.sampling.max_model_len

    def seqs_for(t):
        p_ids = prompts.prompt_ids(tok, t, style)
        items = [("greedy", 0, greedy[t["task_id"]]["token_ids"])]
        for i, txt in enumerate(samples.get(t["task_id"], [])[: C.samples_per_task]):
            items.append(("sample", i, tok(txt, add_special_tokens=False)["input_ids"]))
        return [(kind, idx, p_ids, c[: max_len - len(p_ids)]) for kind, idx, c in items]

    for t in tqdm(todo, desc=f"score {run_dir.name}"):
        items = [x for x in seqs_for(t) if x[3]]
        rec = {"task_id": t["task_id"], "greedy": None, "seqs": []}
        for b in range(0, len(items), C.batch_size):
            batch = items[b:b + C.batch_size]
            L = max(len(p) + len(c) for _, _, p, c in batch)
            ids = torch.full((len(batch), L), tok.pad_token_id or 0, dtype=torch.long)
            att = torch.zeros_like(ids)
            for j, (_, _, p, c) in enumerate(batch):
                ids[j, : len(p) + len(c)] = torch.tensor(p + c)
                att[j, : len(p) + len(c)] = 1
            with torch.no_grad():
                logits = model(input_ids=ids.to(dev), attention_mask=att.to(dev)).logits
            for j, (kind, idx, p, c) in enumerate(batch):
                lg = logits[j, len(p) - 1: len(p) + len(c) - 1].float()      # predicts c
                tgt = torch.tensor(c, device=dev)
                logp1 = torch.log_softmax(lg, -1)
                ent = -(logp1.exp() * logp1).sum(-1)
                rec["seqs"].append({"kind": kind, "idx": idx, "ntok": len(c),
                                    "ent": [round(x, 3) for x in ent.tolist()]})
                if kind == "greedy":
                    lp = [float(torch.log_softmax(lg / T, -1).gather(1, tgt[:, None]).sum()) for T in temps]
                    rec["greedy"] = {"ntok": len(c), "lp": lp}
            del logits
        append_jsonl(out, [rec])
