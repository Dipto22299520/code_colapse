"""Plan v2, piece 4, GPU step: token log-probabilities of the greedy answers under a ban.

The ban suites were sampled without scoring, so their greedy answers have no confidence. This
feeds each greedy answer (its exact token ids) back through the model that wrote it, with the
prompt it was written for. Suite py is scored again as a check against its scores.jsonl.gz.

  python analysis/ban_score.py --root <COLLAPSE_ROOT> --models qwen qwen-cp qwen-pt [--ckpt base]
Needs torch and transformers. Read-only on tasks/ and runs/; resumable per file. Writes
<root>/analysis/ban_calibration/scores/<suite>__<model>__<ckpt>.jsonl.gz:
  {task_id, ntok, lp: [sum log-prob with logits / T, for T in TEMPS], tok: [log-prob per token]}
"""
import argparse
import gzip
import json
from pathlib import Path

SUITES = ("py", "sban", "ctl-self", "ctl-neutral", "ctl-prefix", "sban-syn")
TEMPS = [0.5, 0.67, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0]   # first ten = score.temperatures


def main():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    from collapse import config, prompts
    from collapse.io import read_jsonl

    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--ckpt", default="base")
    ap.add_argument("--weights", help="folder with the checkpoint (default: the released model)")
    ap.add_argument("--batch", type=int, default=16)
    a = ap.parse_args()
    cfg = config.load()
    out = a.root / "analysis/ban_calibration/scores"
    out.mkdir(parents=True, exist_ok=True)
    loaded = None
    for m in a.models:
        w, style = a.weights or config.hub(cfg, m), config.style(cfg, m)
        for s in SUITES:
            f, run = out / f"{s}__{m}__{a.ckpt}.jsonl.gz", a.root / "runs" / s / m / a.ckpt
            if f.exists() or not (run / "greedy.jsonl").exists():
                continue
            if loaded != w:
                tok = AutoTokenizer.from_pretrained(w)
                model = AutoModelForCausalLM.from_pretrained(w, dtype=torch.bfloat16).to("cuda").eval()
                loaded, temps = w, torch.tensor(TEMPS, device="cuda")
            tasks = {t["task_id"]: t for t in read_jsonl(a.root / "tasks" / ("eval.jsonl" if s == "py" else f"{s}.jsonl"))}
            items = []
            for r in read_jsonl(run / "greedy.jsonl"):
                p = prompts.prompt_ids(tok, tasks[r["task_id"]], style)
                c = r["token_ids"][: cfg.sampling.max_model_len - len(p)]
                if c:
                    items.append((r["task_id"], p, c))
            items.sort(key=lambda x: -len(x[1]) - len(x[2]))
            rows = []
            for b in range(0, len(items), a.batch):
                B = items[b:b + a.batch]
                L = max(len(p) + len(c) for _, p, c in B)
                ids = torch.full((len(B), L), tok.pad_token_id or 0)
                att = torch.zeros_like(ids)
                for j, (_, p, c) in enumerate(B):
                    ids[j, :len(p) + len(c)] = torch.tensor(p + c)
                    att[j, :len(p) + len(c)] = 1
                with torch.no_grad():
                    h = model.model(input_ids=ids.cuda(), attention_mask=att.cuda()).last_hidden_state
                    for j, (tid, p, c) in enumerate(B):
                        lg = model.lm_head(h[j, len(p) - 1:len(p) + len(c) - 1]).float()
                        tgt = torch.tensor(c, device="cuda")[:, None]
                        lp = [float(torch.log_softmax(lg / T, -1).gather(1, tgt).sum()) for T in temps]
                        t1 = torch.log_softmax(lg, -1).gather(1, tgt)[:, 0]
                        rows.append({"task_id": tid, "ntok": len(c), "lp": lp, "tok": [round(x, 4) for x in t1.tolist()]})
            rows.sort(key=lambda r: r["task_id"])
            tmp = f.with_suffix(".tmp")
            with gzip.open(tmp, "wt", encoding="utf-8") as g:
                g.writelines(json.dumps(r) + "\n" for r in rows)
            tmp.replace(f)
            print(f"{s}/{m}/{a.ckpt}: {len(rows)} greedy answers scored", flush=True)


if __name__ == "__main__":
    main()
