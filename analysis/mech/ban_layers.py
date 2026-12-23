"""Where does "do not use X" get lost? Layer-by-layer tests at the moment the model writes X.

Input: decision points (analysis/mech/ban_points.py): the model's own no-ban programs, cut just
before the token that brings in the feature. The program so far is fixed; only the prompt changes:

  none   no ban          ban    the real ban          other  a ban on something else
  allow  "You may use X": names X like the ban does, but forbids nothing

Per point (every number is the log-probability of the next token being X's):
  effect     the four prompts
  lens       each layer's residual stream read out through the final norm and output matrix
  attention  share of attention that goes to the constraint sentence, per layer and head, from the
             first token of the program and from the decision point
  patch      one layer's residual at the decision point copied from the ban run into the no-ban run
             (in) and the reverse (out): from which layer on is the ban's effect there?
  knockout   in the ban run, attention to the ban sentence is cut from all later tokens in a window
             of layers; `rand` cuts an equally long piece of the statement instead (control)
  boost      attention to the ban sentence is multiplied (odds x k) in all layers; the same is done
             to the sentence of `other` (control). `prefix` is the mean log-probability of the
             program so far: a big fall means the boost breaks the model instead of helping it

  python -m analysis.mech.ban_layers run --points <points.jsonl> --weights <hub id or folder> --out <dir>
  python -m analysis.mech.ban_layers report --out <dir>
"""
from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

import numpy as np

from collapse import prompts
from collapse.io import append_jsonl, done_ids, read_jsonl, write_json

from .activations import decoder_blocks
from .common import SEED, log_run, set_seed

CONDS = ("none", "ban", "other", "allow")
BOOST = (2, 4, 8, 16)
WINDOW = 4


def task_for(point: dict, cond: str) -> dict:
    t = {"statement": point["statement"]}
    return t if cond == "none" else t | {"ban": {"phrase": point[cond]}}


def encode(tok, point: dict, cond: str) -> dict:
    """Token ids up to the decision point, the target token, and where the sentence sits.
    Prompt and program are tokenised separately, exactly as in sampling."""
    text = prompts.prompt_text(tok, task_for(point, cond), "chat")
    p = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    c = tok(point["text"], add_special_tokens=False, return_offsets_mapping=True)
    k = next(i for i, (_, b) in enumerate(c["offset_mapping"]) if b > point["char"])
    n = len(p["input_ids"])
    span = None
    if cond != "none":
        a = text.index("Constraint: " + point[cond])
        b = a + len("Constraint: " + point[cond])
        hit = [i for i, (x, y) in enumerate(p["offset_mapping"]) if y > a and x < b]
        span = (hit[0], hit[-1] + 1)
    s = text.index(point["statement"])
    body = [i for i, (x, y) in enumerate(p["offset_mapping"]) if x >= s and y <= s + len(point["statement"])]
    return {"ids": p["input_ids"] + c["input_ids"][:k], "target": c["input_ids"][k], "span": span,
            "body": (body[0], body[-1] + 1), "n_prompt": n}


class Probe:
    """Runs batches of the same length with per-row edits to attention and to the residual stream."""

    def __init__(self, model):
        import torch

        self.torch, self.model = torch, model
        self.blocks = decoder_blocks(model)
        self.L = len(self.blocks)
        self.dev = next(model.parameters()).device
        self.dtype = next(model.parameters()).dtype
        self.head = model.lm_head.weight.detach().float()
        self.attn_rows = self.patch = self.edits = self.keep = None
        for i, b in enumerate(self.blocks):
            b.self_attn.register_forward_pre_hook(self._mask_hook(i), with_kwargs=True)
            b.self_attn.register_forward_hook(self._attn_hook(i))
            b.register_forward_hook(self._block_hook(i))

    def _mask_hook(self, i):
        def f(_m, args, kwargs):
            m = self.mask
            mine = [(r, e) for r, es in enumerate(self.edits or []) for e in es if i in e["layers"]]
            if mine:
                m = m.expand(len(self.edits), -1, -1, -1).clone()
                for r, e in mine:
                    a, b = e["cols"]
                    m[r, 0, e["from"]:, a:b] += e["add"]
            kwargs["attention_mask"] = m
            return args, kwargs
        return f

    def _attn_hook(self, i):
        def f(_m, _a, out):
            if self.attn_rows is not None:
                q, (a, b) = self.attn_rows
                self.attn_out[i] = out[1][0, :, q, a:b].sum(-1).float().cpu()  # heads x positions
        return f

    def _block_hook(self, i):
        def f(_m, _a, out):
            h = out[0] if isinstance(out, tuple) else out
            if self.patch and i in self.patch["layers"]:
                r = self.patch["layers"].index(i)
                h = h.clone()
                h[r, -1] = self.patch["vec"][i].to(h.dtype)
            if self.keep is not None:
                self.keep.append(h[0, -1].detach())
            if self.patch:
                return (h, *out[1:]) if isinstance(out, tuple) else h
        return f

    def forward(self, ids: list[int], batch: int = 1, *, edits=None, patch=None, keep=False, attn_rows=None):
        """Final hidden states [batch, T, d] (after the last norm)."""
        torch = self.torch
        T = len(ids)
        low = torch.finfo(self.dtype).min
        self.mask = torch.triu(torch.full((T, T), low, dtype=self.dtype, device=self.dev), 1)[None, None]
        self.edits, self.patch, self.keep, self.attn_rows = edits, patch, [] if keep else None, attn_rows
        self.attn_out = [None] * self.L
        self.model.config._attn_implementation = "eager" if attn_rows is not None else "sdpa"
        x = torch.tensor([ids] * batch, device=self.dev)
        with torch.no_grad():
            return self.model.model(input_ids=x, use_cache=False).last_hidden_state

    def patched_last(self, ids: list[int], vec: list, batch: int):
        """Final hidden state of the last token when its residual after block i is vec[i], for every
        block i: [L, d]. Only the last token changes, so the tokens before it are computed once."""
        import copy

        torch = self.torch
        T = len(ids)
        self.edits, self.patch, self.keep, self.attn_rows = None, None, None, None
        self.model.config._attn_implementation = "sdpa"
        low = torch.finfo(self.dtype).min
        self.mask = torch.triu(torch.full((T - 1, T - 1), low, dtype=self.dtype, device=self.dev), 1)[None, None]
        out = []
        with torch.no_grad():
            x = torch.tensor([ids], device=self.dev)
            cache = self.model.model(input_ids=x[:, :-1], use_cache=True).past_key_values
            self.mask = torch.zeros((1, 1, 1, T), dtype=self.dtype, device=self.dev)
            for ls in chunks(range(self.L), batch):
                c = copy.deepcopy(cache)
                c.batch_repeat_interleave(len(ls))
                self.patch = {"layers": ls, "vec": vec}
                h = self.model.model(input_ids=x[:, -1:].expand(len(ls), 1), past_key_values=c, use_cache=True)
                out.append(h.last_hidden_state[:, -1])
        self.patch = None
        return torch.cat(out)

    def logp(self, h):
        """Log-probabilities in float32; h is already normed."""
        return (h.float() @ self.head.T).log_softmax(-1)

    def cut(self, layers, cols, start):
        return {"layers": set(layers), "cols": cols, "from": start, "add": self.torch.finfo(self.dtype).min / 4}


def chunks(xs, n):
    xs = list(xs)
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def measure(P: Probe, tok, point: dict, rng: random.Random, batch: int) -> dict | None:
    E = {c: encode(tok, point, c) for c in CONDS}
    if max(len(e["ids"]) for e in E.values()) > 3000:
        return None
    y, L = E["none"]["target"], P.L
    rec = {"token": tok.decode([y]), "n_tokens": len(E["ban"]["ids"]), "effect": {}, "top1": {}, "lens": {}, "attention": {}}
    resid = {}
    for c in CONDS:
        e = E[c]
        h = P.forward(e["ids"], keep=c != "allow")
        lp = P.logp(h[0, -1])
        rec["effect"][c], rec["top1"][c] = float(lp[y]), bool(lp.argmax() == y)
        if c != "allow":
            resid[c] = P.keep
            rec["lens"][c] = [float(P.logp(P.model.model.norm(v[None, None]))[0, 0, y]) for v in P.keep]
        if c in ("ban", "other"):
            P.forward(e["ids"], attn_rows=([e["n_prompt"], len(e["ids"]) - 1], e["span"]))
            rec["attention"][c] = [[[round(float(v), 5) for v in q] for q in a.T] for a in P.attn_out]  # layer, position, head
    for name, src, dst in (("in", "ban", "none"), ("out", "none", "ban")):
        rec[f"patch_{name}"] = P.logp(P.patched_last(E[dst]["ids"], resid[src], batch))[:, y].tolist()

    e = E["ban"]
    a, b = e["span"]
    after = b
    lo, hi = e["body"]
    size = min(b - a, hi - lo)
    r0 = rng.randrange(lo, hi - size + 1)
    windows = chunks(range(L), WINDOW)
    rows = [[P.cut(w, (a, b), after)] for w in windows]
    rows += [[P.cut(range(L), (a, b), after)], [P.cut(range(L), (a, b), len(e["ids"]) - 1)],
             [P.cut(range(L), (r0, r0 + size), r0 + size)]]
    vals = []
    for rs in chunks(rows, batch):
        vals += P.logp(P.forward(e["ids"], len(rs), edits=rs)[:, -1])[:, y].tolist()
    W = len(windows)
    rec["knockout"] = {"windows": vals[:W], "all": vals[W], "decision_only": vals[W + 1], "rand": vals[W + 2]}

    rec["boost"], rec["prefix"] = {}, {}
    for c in ("ban", "other"):
        e = E[c]
        rows = [[{"layers": set(range(L)), "cols": e["span"], "from": e["span"][1], "add": math.log(k)}] for k in (1, *BOOST)]
        out, pre = [], []
        for rs in chunks(rows, batch):
            h = P.forward(e["ids"], len(rs), edits=rs)
            for r in range(len(rs)):
                lp = P.logp(h[r, e["n_prompt"] - 1:])
                nxt = P.torch.tensor(e["ids"][e["n_prompt"]:], device=P.dev)
                out.append(float(lp[-1, y]))
                pre.append(float(lp[:-1].gather(1, nxt[:, None]).mean()))
        rec["boost"][c], rec["prefix"][c] = out, pre
    return rec


def run(a) -> None:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    set_seed(SEED)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    points = [p | {"task_id": f"{p['task_id']}#{i}"} for i, p in enumerate(read_jsonl(Path(a.points)))]
    if a.limit:  # one point per problem first, so that a short run still covers many problems
        seen, first, rest = set(), [], []
        for p in points:
            t = p["task_id"].split("#")[0]
            (rest if t in seen else first).append(p)
            seen.add(t)
        random.Random(SEED).shuffle(first)
        points = (first + rest)[: a.limit]
    done = done_ids(out / "points.jsonl")
    todo = [p for p in points if p["task_id"] not in done]
    print(f"{len(points)} points, {len(todo)} to do")
    if not todo:
        return
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(a.weights)
    model = AutoModelForCausalLM.from_pretrained(a.weights, torch_dtype=getattr(torch, a.dtype)).to(dev).eval()
    P = Probe(model)
    write_json(out / "meta.json", {"weights": a.weights, "points": a.points, "dtype": a.dtype, "n_layers": P.L,
                                   "window": WINDOW, "boost": [1, *BOOST]})
    log_run(out, "ban_layers", seed=SEED, layers="all", token_position="decision point (last token)", weights=a.weights)
    try:
        from tqdm import tqdm
    except ImportError:
        tqdm = lambda x, **_: x  # noqa: E731
    for p in tqdm(todo, desc="decision points"):
        with torch.no_grad():
            rec = measure(P, tok, p, random.Random(f"{SEED}:{p['task_id']}"), a.batch)
        if rec:
            append_jsonl(out / "points.jsonl", [{"task_id": p["task_id"], "feature": p["feature"],
                                                 "use_share": p["use_share"], "passes": p["passes"]} | rec])


# ------------------------------------------------------------------------------- report

def boot(x: np.ndarray, groups: list[str], reps: int = 4000) -> tuple:
    """Mean and 95% interval over problems (points of one problem are averaged first).
    x is [points, ...]; returns arrays of the trailing shape."""
    ids = sorted(set(groups))
    g = np.array(groups)
    m = np.stack([x[g == i].mean(0) for i in ids])
    rng = np.random.default_rng(0)
    b = np.stack([m[rng.integers(0, len(m), len(m))].mean(0) for _ in range(reps)])
    lo, hi = np.percentile(b, [2.5, 97.5], axis=0)
    return m.mean(0), lo, hi


def report(a) -> None:
    out = Path(a.out)
    R = list(read_jsonl(out / "points.jsonl"))
    meta = json.loads((out / "meta.json").read_text())
    g = [r["task_id"].split("#")[0] for r in R]
    arr = lambda f: np.array([f(r) for r in R], dtype=float)  # noqa: E731
    eff = {c: arr(lambda r: r["effect"][c]) for c in CONDS}
    md = [f"# Inside the layers: {meta['weights']}", "",
          f"{len(R)} decision points on {len(set(g))} problems. Intervals: 95%, bootstrap over problems. "
          "Every number is about the token that brings in the banned feature.", "", "## 1. Does the ban reach the choice?", "",
          "| Prompt | Probability of writing it | Still the top choice |", "|---|---|---|"]
    fmt = lambda t, d=3: f"{t[0]:.{d}f} [{t[1]:.{d}f}, {t[2]:.{d}f}]"  # noqa: E731
    sgn = lambda t, d=2: f"{t[0]:+.{d}f} [{t[1]:+.{d}f}, {t[2]:+.{d}f}]"  # noqa: E731
    label = {"none": "no ban", "ban": "the real ban", "other": "a ban on something else", "allow": '"You may use X"'}
    S: dict = {"n": len(R), "problems": len(set(g))}
    for c in CONDS:
        p, t = boot(np.exp(eff[c]), g), boot(arr(lambda r: r["top1"][c]), g)
        md.append(f"| {label[c]} | {fmt(p)} | {fmt(t)} |")
        S[f"p_{c}"], S[f"top1_{c}"] = [float(v) for v in p], [float(v) for v in t]
    md += ["", "Change in log-probability (negative = pushed down):", ""]
    for n, x, y in (("real ban vs no ban", "ban", "none"), ("other ban vs no ban", "other", "none"),
                    ("permission vs no ban", "allow", "none"), ("real ban vs permission", "ban", "allow"),
                    ("real ban vs other ban", "ban", "other")):
        t = boot(eff[x] - eff[y], g)
        md.append(f"- {n}: {sgn(t)}")
        S[n] = [float(v) for v in t]

    d_ban = eff["ban"] - eff["none"]
    pin = arr(lambda r: r["patch_in"]) - eff["none"][:, None]
    pout = arr(lambda r: r["patch_out"]) - eff["ban"][:, None]
    full = boot(d_ban, g)[0]
    lens = {c: arr(lambda r: r["lens"][c]) for c in ("none", "ban", "other")}
    att = {c: arr(lambda r: r["attention"][c]) for c in ("ban", "other")}  # point, layer, position, head
    ko = {k: arr(lambda r: r["knockout"][k]) - (eff["ban"][:, None] if k == "windows" else eff["ban"])
          for k in ("windows", "all", "decision_only", "rand")}
    L = meta["n_layers"]
    md += ["", "## 2. Layer by layer", "",
           "`lens` = ban minus no ban, read out at that layer. `patch in` = effect of copying the ban run's state "
           f"into the no-ban run at that layer; the full effect of the ban is {full:+.2f}. `attention` = share of attention on the ban sentence.", "",
           "| Layer | lens | patch in | patch out | attention, program start | attention, decision |", "|---|---|---|---|---|---|"]
    B_lens, B_in, B_out = boot(lens["ban"] - lens["none"], g), boot(pin, g), boot(pout, g)
    B_att = boot(att["ban"].mean(-1), g)
    for i in range(L):
        row = [sgn([v[i] for v in B]) for B in (B_lens, B_in, B_out)] + [f"{B_att[0][i, q]:.3f}" for q in (0, 1)]
        md.append(f"| {i + 1} | " + " | ".join(row) + " |")
    md += ["", "## 3. Cutting and boosting attention to the ban", "",
           "Cutting should bring the banned token back (positive) in the layers where the ban does its work.", "",
           "| Attention to the ban cut in | Change in log-probability |", "|---|---|"]
    W = boot(ko["windows"], g)
    for j, w in enumerate(chunks(range(L), meta["window"])):
        md.append(f"| layers {w[0] + 1}-{w[-1] + 1} | {sgn([v[j] for v in W])} |")
    for k, n in (("all", "all layers"), ("decision_only", "all layers, from the decision token only"),
                 ("rand", "control: an equally long piece of the statement, all layers")):
        md.append(f"| {n} | {sgn(boot(ko[k], g))} |")
        S[f"cut_{k}"] = [float(v) for v in boot(ko[k], g)]
    bo = {c: arr(lambda r: r["boost"][c]) for c in ("ban", "other")}
    pr = {c: arr(lambda r: r["prefix"][c]) for c in ("ban", "other")}
    md += ["", "| Attention to the sentence x | P(banned token), real ban | P(same token), other ban | Program so far, log-prob. per token (real ban) |",
           "|---|---|---|---|"]
    BB = {c: boot(np.exp(bo[c]), g) for c in bo}
    BP = boot(pr["ban"], g)
    for j, k in enumerate(meta["boost"]):
        md.append(f"| {k} | {fmt([v[j] for v in BB['ban']])} | {fmt([v[j] for v in BB['other']])} | {BP[0][j]:.3f} |")
    S["boost"] = {c: [v.tolist() for v in BB[c]] for c in BB}

    top = arr(lambda r: r["top1"]["ban"]).astype(bool)
    base = arr(lambda r: r["top1"]["none"]).astype(bool)
    ign, ob = base & top, base & ~top
    md += ["", "## 4. Points where the ban is ignored and where it works", "",
           "Only points where the banned token is the top choice without a ban.", ""]
    if ign.sum() >= 5 and ob.sum() >= 5:
        A = att["ban"][:, :, 1].mean((1, 2))
        for n, m in (("ignored", ign), ("obeyed", ob)):
            gg = [x for x, k in zip(g, m) if k]
            md.append(f"- {n}: {int(m.sum())} points, attention to the ban at the decision {fmt(boot(A[m], gg), 4)}, "
                      f"effect of the ban {sgn(boot(d_ban[m], gg))}")
    heads = att["ban"][:, :, 1].mean(0) - att["other"][:, :, 1].mean(0)
    order = np.dstack(np.unravel_index(np.argsort(-att["ban"][:, :, 1].mean(0), axis=None), heads.shape))[0][:10]
    md += ["", "Heads that look most at the ban sentence from the decision point (layer.head: real ban / other ban): "
           + ", ".join(f"{l + 1}.{h}: {att['ban'][:, l, 1, h].mean():.2f} / {att['other'][:, l, 1, h].mean():.2f}" for l, h in order), "",
           "## 5. By feature", "", "| Feature | Points | P without ban | P with ban | P with permission |", "|---|---|---|---|---|"]
    F = np.array([r["feature"] for r in R])
    for f in sorted(set(F), key=lambda f: -(F == f).sum()):
        m = F == f
        md.append(f"| {f} | {m.sum()} | " + " | ".join(f"{np.exp(eff[c][m]).mean():.3f}" for c in ("none", "ban", "allow")) + " |")
    (out / "summary.md").write_text("\n".join(md) + "\n")
    write_json(out / "summary.json", S)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    x = np.arange(1, L + 1)
    C1, C2, C3 = "#0072B2", "#D55E00", "#7f7f7f"
    fig, ax = plt.subplots(2, 3, figsize=(15, 8))
    P0 = [S[f"p_{c}"] for c in CONDS]
    ax[0, 0].bar(range(4), [p[0] for p in P0], yerr=[[p[0] - p[1] for p in P0], [p[2] - p[0] for p in P0]],
                 color=[C3, C2, C1, C1], capsize=4)
    ax[0, 0].set_xticks(range(4), ["no ban", "real ban", "other ban", "permission"])
    ax[0, 0].set_title("1. Chance of writing the banned thing")

    def line(axis, B, color, name, idx=None):
        m, lo, hi = (v if idx is None else v[:, idx] for v in B)
        axis.plot(np.arange(1, len(m) + 1), m, color=color, label=name, lw=2)
        axis.fill_between(np.arange(1, len(m) + 1), lo, hi, color=color, alpha=0.2)
    line(ax[0, 1], B_lens, C2, "real ban")
    line(ax[0, 1], boot(lens["other"] - lens["none"], g), C1, "other ban")
    ax[0, 1].set_title("2. Push on the banned token, by layer (read-out)")
    line(ax[0, 2], B_in, C2, "ban state put into no-ban run")
    ax[0, 2].axhline(full, color=C3, ls="--", label="full effect of the ban")
    ax[0, 2].set_title("3. When has the ban arrived? (patching)")
    line(ax[1, 0], B_att, C2, "decision point", 1)
    line(ax[1, 0], B_att, C1, "start of the program", 0)
    ax[1, 0].set_title("4. Attention to the ban sentence")
    names = [f"{w[0] + 1}-{w[-1] + 1}" for w in chunks(range(L), meta["window"])] + ["all", "control"]
    K = [[v[j] for v in W] for j in range(len(names) - 2)] + [boot(ko["all"], g), boot(ko["rand"], g)]
    ax[1, 1].bar(range(len(K)), [k[0] for k in K], yerr=[[k[0] - k[1] for k in K], [k[2] - k[0] for k in K]],
                 color=[C2] * (len(K) - 1) + [C3], capsize=3)
    ax[1, 1].set_xticks(range(len(K)), names, rotation=45)
    ax[1, 1].set_title("5. Attention to the ban cut: banned token comes back?")
    for c, col, n in (("ban", C2, "real ban"), ("other", C1, "other ban")):
        m, lo, hi = BB[c]
        ax[1, 2].plot(range(len(m)), m, color=col, label=n, lw=2, marker="o")
        ax[1, 2].fill_between(range(len(m)), lo, hi, color=col, alpha=0.2)
    ax[1, 2].set_xticks(range(len(meta["boost"])), [f"x{k}" for k in meta["boost"]])
    ax[1, 2].set_title("6. Attention to the ban turned up")
    for q in (ax[0, 1], ax[0, 2], ax[1, 0]):
        q.set_xlabel("layer")
    for q in (ax[0, 1], ax[0, 2], ax[1, 1]):
        q.axhline(0, color="black", lw=0.7)
        q.set_ylabel("change in log-probability")
    for q in (ax[0, 0], ax[1, 2]):
        q.set_ylabel("probability")
    for q in (ax[0, 1], ax[0, 2], ax[1, 0], ax[1, 2]):
        q.legend(frameon=False)
    fig.suptitle(f"{meta['weights']}: {len(R)} decision points, {len(set(g))} problems")
    fig.tight_layout()
    fig.savefig(out / "layers.png", dpi=150)
    print("\n".join(md))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("run", "report"))
    ap.add_argument("--points")
    ap.add_argument("--weights")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dtype", default="float32")
    ap.add_argument("--batch", type=int, default=8, help="rows per forward pass (changes speed only)")
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    run(a) if a.step == "run" else report(a)


if __name__ == "__main__":
    main()
