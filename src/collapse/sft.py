"""Full-parameter SFT with checkpoints saved along the way.

fp32 master weights + bf16 autocast + gradient checkpointing: a 1.5B model needs ~30 GB,
which fits an A100 40 GB. Loss is on the assistant reply only. Checkpoints go to
<ckpt_root>/<suite>/<model>/step-XXXXXX (bf16 safetensors, with a DONE marker). After each
save the optimizer state is written to _resume/ so a dropped session continues from the last
checkpoint.
"""
from __future__ import annotations

import math
import random
import shutil
from pathlib import Path

from tqdm import tqdm

from . import prompts
from .io import read_jsonl, write_json


def _encode(tok, row, max_len):
    prompt = prompts.render(tok, row["messages"])
    full = prompts.render(tok, row["messages"], row["response"])
    if not full.startswith(prompt):
        raise ValueError("chat template does not extend the prompt; cannot mask the prompt tokens")
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    f = tok(full, add_special_tokens=False)["input_ids"]
    if len(f) > max_len:
        return None
    return f, [-100] * len(p) + f[len(p):]


def save_model(model, tok, path: Path, meta: dict):
    import torch

    tmp = path.with_name(path.name + ".tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    model.save_pretrained(tmp, safe_serialization=True,
                          state_dict={k: v.to(torch.bfloat16) for k, v in model.state_dict().items()})
    tok.save_pretrained(tmp)
    cfg_path = tmp / "config.json"
    import json

    c = json.loads(cfg_path.read_text())
    c["torch_dtype"] = "bfloat16"
    cfg_path.write_text(json.dumps(c, indent=1))
    write_json(tmp / "train_meta.json", meta)
    (tmp / "DONE").touch()
    shutil.rmtree(path, ignore_errors=True)
    tmp.rename(path)


def train(data_file: Path, base: str, out_dir: Path, cfg) -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup

    S = cfg.sft
    torch.manual_seed(S.seed)
    tok = AutoTokenizer.from_pretrained(base)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    rows = list(read_jsonl(data_file))
    data = [e for e in (_encode(tok, r, S.max_len) for r in rows) if e]
    print(f"{len(data)} / {len(rows)} SFT examples fit in {S.max_len} tokens")

    eff = S.batch_size * S.grad_accum
    steps_per_epoch = math.ceil(len(data) / eff)
    total = steps_per_epoch * S.epochs
    save_at = sorted({max(1, round(f * total)) for f in S.checkpoint_fracs})
    print(f"{total} optimizer steps; checkpoints at {save_at}")

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.float32).to(dev)
    if S.get("grad_ckpt", True): model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.config.use_cache = False
    if S.get("optim", "adamw") == "adamw8bit":  # ~9 GB less than AdamW at 1.5B: fits a 24 GB card
        import bitsandbytes as bnb

        opt = bnb.optim.AdamW8bit(model.parameters(), lr=S.lr, weight_decay=S.weight_decay, betas=(0.9, 0.95))
    else:
        opt = torch.optim.AdamW(model.parameters(), lr=S.lr, weight_decay=S.weight_decay, betas=(0.9, 0.95), fused=dev == "cuda")
    sched = get_cosine_schedule_with_warmup(opt, max(1, int(S.warmup_frac * total)), total)

    # Fixed example order for all epochs, so a resumed run sees the same batches.
    order = []
    for ep in range(S.epochs):
        idx = list(range(len(data)))
        random.Random(S.seed + ep).shuffle(idx)
        order += [idx[i:i + eff] for i in range(0, len(idx), eff)]

    resume = out_dir / "_resume"
    step = 0
    if (resume / "state.pt").exists():
        st = torch.load(resume / "state.pt", map_location="cpu", weights_only=False)
        last = out_dir / f"step-{st['step']:06d}"
        if (last / "DONE").exists():
            model.load_state_dict(AutoModelForCausalLM.from_pretrained(last, torch_dtype=torch.float32).state_dict())
            opt.load_state_dict(st["opt"])
            sched.load_state_dict(st["sched"])
            step = st["step"]
            print(f"resumed from step {step}")
    if step >= total:
        print("training already finished")
        return

    model.train()
    bar = tqdm(total=total, initial=step, desc="sft")
    while step < total:
        group = order[step]
        opt.zero_grad(set_to_none=True)
        n_tok = sum(sum(1 for x in data[i][1] if x != -100) for i in group)
        loss_sum = 0.0
        for mb in range(0, len(group), S.batch_size):
            ex = [data[i] for i in group[mb:mb + S.batch_size]]
            L = max(len(e[0]) for e in ex)
            ids = torch.full((len(ex), L), tok.pad_token_id, dtype=torch.long)
            lab = torch.full((len(ex), L), -100, dtype=torch.long)
            att = torch.zeros((len(ex), L), dtype=torch.long)
            for j, (f, l) in enumerate(ex):
                ids[j, : len(f)] = torch.tensor(f)
                lab[j, : len(l)] = torch.tensor(l)
                att[j, : len(f)] = 1
            ids, lab, att = ids.to(dev), lab.to(dev), att.to(dev)
            with torch.autocast(dev, dtype=torch.bfloat16, enabled=dev == "cuda"):
                hidden = model.model(input_ids=ids, attention_mask=att).last_hidden_state
                # project only the positions that predict reply tokens (vocab is ~150k wide)
                keep = lab[:, 1:] != -100
                logits = model.lm_head(hidden[:, :-1][keep])
            # token-level mean over the whole optimizer step
            loss = torch.nn.functional.cross_entropy(logits.float(), lab[:, 1:][keep], reduction="sum") / n_tok
            loss.backward()
            loss_sum += float(loss)
            del hidden, logits, loss
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        sched.step()
        step += 1
        bar.update()
        bar.set_postfix(loss=f"{loss_sum:.4f}", lr=f"{sched.get_last_lr()[0]:.2e}")
        if step in save_at:
            path = out_dir / f"step-{step:06d}"
            save_model(model, tok, path, {"step": step, "total": total, "epoch": step / steps_per_epoch,
                                          "base": base, "data": str(data_file), "loss": loss_sum})
            resume.mkdir(parents=True, exist_ok=True)
            torch.save({"step": step, "opt": opt.state_dict(), "sched": sched.state_dict()}, resume / "state.pt.tmp")
            (resume / "state.pt.tmp").replace(resume / "state.pt")
    bar.close()
    shutil.rmtree(resume, ignore_errors=True)  # 12 GB of optimizer state; not needed after the last step


def interpolate(base: str, tuned: Path, alphas: list[float], out_dir: Path) -> list[Path]:
    """theta(alpha) = (1 - alpha) * base + alpha * tuned. No retraining."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(tuned)
    b = AutoModelForCausalLM.from_pretrained(base, torch_dtype=torch.float32).state_dict()
    model = AutoModelForCausalLM.from_pretrained(tuned, torch_dtype=torch.float32)
    t = {k: v.clone() for k, v in model.state_dict().items()}
    paths = []
    for a in alphas:
        path = out_dir / f"interp-{a:.2f}"
        if (path / "DONE").exists():
            paths.append(path)
            continue
        model.load_state_dict({k: (1 - a) * b[k] + a * t[k] for k in t})
        save_model(model, tok, path, {"alpha": a, "base": base, "tuned": str(tuned)})
        paths.append(path)
    return paths
