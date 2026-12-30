"""Tables and in-text numbers of the paper, written from the saved summaries.

Every number in paper/main.tex comes from here: tables as paper/generated/tab_*.tex, single numbers as
\\val{key} macros in paper/generated/numbers.tex. Nothing is typed by hand, so the text cannot drift
from the results. Reads only summary files (no model output).

Usage:  python analysis/paper_tables.py --root results --out paper/generated
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HUMAN = "human"
UMODELS = ["qwen05", "qwen", "qwen3b", "qwen7b", "deepseek", "deepseek7b"]
BMODELS = ["qwen", "qwen3b", "qwen7b", "deepseek", "deepseek7b"]
VARIANTS = {"all": "Whole approach", "calls": "Without syntax forms", "used": "Without bare imports"}
MEASURES = {"alike": "Alike", "identical": "Identical"}
WORD = {"sban": "after instructions", "sban-strong": "hard requirement", "sban-end": "after statement", "sban-sys": "system message"}


class Numbers:
    def __init__(self):
        self.v: dict[str, str] = {}

    def put(self, key: str, text: str):
        assert key not in self.v, key
        self.v[key] = text

    def stat(self, key: str, d: dict):
        """est with interval, in the formats the text uses."""
        if d.get("est") is None:
            return
        e, lo, hi = d["est"], d["lo"], d["hi"]
        self.put(key, f"{e:.3f}")
        self.put(key + ":2", f"{e:.2f}")
        self.put(key + ":ci", f"[{lo:.3f}, {hi:.3f}]".replace("-", "$-$"))
        self.put(key + ":s", f"{e:+.3f}".replace("-", "$-$"))
        self.put(key + ":s2", f"{e:+.2f}".replace("-", "$-$"))
        self.put(key + ":sci", f"[{lo:+.3f}, {hi:+.3f}]".replace("-", "$-$"))
        self.put(key + ":p", f"{e:.0%}".replace("%", "\\%"))
        self.put(key + ":pci", f"[{lo:.0%}, {hi:.0%}]".replace("%", "\\%"))
        self.put(key + ":pp", f"{e * 100:.0f}")
        self.put(key + ":ppci", f"[{lo * 100:.0f}, {hi * 100:.0f}]")
        if "n" in d:
            self.put(key + ":n", str(d["n"]))

    def num(self, key: str, x: float):
        self.put(key, f"{x:.3f}")
        self.put(key + ":2", f"{x:.2f}")
        self.put(key + ":p", f"{x:.0%}".replace("%", "\\%"))
        self.put(key + ":p1", f"{x:.1%}".replace("%", "\\%"))

    def tex(self) -> str:
        L = ["% Written by analysis/paper_tables.py. Do not edit.",
             "\\makeatletter",
             "\\newcommand{\\val}[1]{\\ifcsname val@#1\\endcsname\\csname val@#1\\endcsname\\else\\textbf{??#1??}\\fi}"]
        L += [f"\\expandafter\\def\\csname val@{k}\\endcsname{{{v}}}" for k, v in sorted(self.v.items())]
        return "\n".join(L + ["\\makeatother", ""])


def ci(d, signed=False):
    if d.get("est") is None:
        return "--"
    s = "+" if signed else ""
    return f"{d['est']:{s}.3f} {{\\small[{d['lo']:{s}.3f}, {d['hi']:{s}.3f}]}}".replace("-", "$-$")


def pct(d):
    return f"{d['est']:.0%} {{\\small[{d['lo']:.0%}, {d['hi']:.0%}]}}".replace("%", "\\%")


def uniformity(S: dict, N: Numbers, out: Path):
    lab = {m: v["label"] for m, v in S["models"].items()}
    N.put("n.free", str(S["n_tasks"]))
    for m in UMODELS:
        N.num(f"valid.{m}", S["valid"][m])
        N.num(f"correct.{m}", S["correct"][m])
    for v in VARIANTS:
        for k in MEASURES:
            o, p = S[f"{v}.{k}"], f"u.{v}.{k}"
            N.stat(f"{p}.people", o["within"][HUMAN])
            for m in UMODELS:
                N.stat(f"{p}.within.{m}", o["within"][m])
                N.stat(f"{p}.withind.{m}", o["within_minus_people"][m])
                N.stat(f"{p}.withpeople.{m}", o["with_people"][m])
                N.stat(f"{p}.withpeopled.{m}", o["with_people_minus_people"][m])
                c = o["correct_only"]
                N.stat(f"{p}.ok.{m}", c["within"][m])
                N.stat(f"{p}.okd.{m}", c["within_minus_people"][m])
                N.stat(f"{p}.okpeople.{m}", c["with_people"][m])
                N.stat(f"{p}.okpeopled.{m}", c["with_people_minus_people"][m])
                N.stat(f"{p}.wrong.{m}", c["wrong"][m])
                N.stat(f"{p}.wrongd.{m}", c["wrong_minus_people"][m])
            for name, d in o["cross"].items():
                N.stat(f"{p}.cross.{name}", d)
            for name, d in o["correct_only"]["cross"].items():
                N.stat(f"{p}.okcross.{name}", d)
            for grp in ("five", "six"):
                cm = o["correct_only"]["common"][grp]
                N.put(f"{p}.{grp}.n", str(cm["n"]))
                N.stat(f"{p}.{grp}.people", cm["people"])
                for m in UMODELS:
                    if m in cm:
                        N.stat(f"{p}.{grp}.{m}", cm[m])
                        N.stat(f"{p}.{grp}d.{m}", cm[m + "_minus_people"])
            for q, d in o["size"].items():
                N.stat(f"{p}.size.all.{q.replace('|', '.')}", d["all"])
                N.stat(f"{p}.size.ok.{q.replace('|', '.')}", d["correct"])
            b = o["ban"]
            N.stat(f"{p}.ban.people", b["people_avoiding"])
            N.stat(f"{p}.ban.cross", b["two_models_other_family"])
            N.stat(f"{p}.ban.crossd", b["two_models_other_family_minus_people"])
            N.stat(f"{p}.ban.okcross", b["obeyok_two_models_other_family"])
            N.stat(f"{p}.ban.okcrossd", b["obeyok_two_models_other_family_minus_people"])
            for m in BMODELS:
                N.stat(f"{p}.ban.obey.{m}", b["obey_within"][m])
                N.stat(f"{p}.ban.obeyd.{m}", b["obey_within_minus_people"][m])
                N.stat(f"{p}.ban.free.{m}", b["free_within"][m])
                N.stat(f"{p}.ban.with.{m}", b["ban_within"][m])
                N.stat(f"{p}.ban.delta.{m}", b["ban_minus_free"][m])
                N.stat(f"{p}.ban.obeyok.{m}", b["obeyok_within"][m])
                N.stat(f"{p}.ban.obeyokd.{m}", b["obeyok_within_minus_people"][m])
    c = S["contested"]
    N.put("contested.n", str(c["n_pairs"]))
    N.stat("contested.people", c["decided"][HUMAN])
    for m in UMODELS:
        N.stat(f"contested.{m}", c["decided"][m])
        N.num(f"contested.extreme.{m}", c["extreme_share"][m])
    N.stat("banned.use.people", S["banned_feature"]["use"][HUMAN])

    # ---- main table: how alike two programs are
    o = S["all.alike"]
    k = o["correct_only"]
    L = ["\\begin{tabular}{lcccrcc}", "\\toprule",
         " & \\multicolumn{2}{c}{All programs that parse} & \\multicolumn{4}{c}{Correct programs only} \\\\",
         "\\cmidrule(lr){2-3}\\cmidrule(lr){4-7}",
         "Two programs from & Alike & minus two people & Alike & Problems & minus two people & with a person's, minus two people \\\\", "\\midrule",
         f"Two people & {ci(o['within'][HUMAN])} & & & & & \\\\"]
    for m in UMODELS:
        if m == "deepseek":
            L.append("\\addlinespace")
        L.append(f"{lab[m]} & {ci(o['within'][m])} & {ci(o['within_minus_people'][m], True)} & {ci(k['within'][m])} & {k['within'][m]['n']} & "
                 f"{ci(k['within_minus_people'][m], True)} & {ci(k['with_people_minus_people'][m], True)} \\\\")
    x = k["cross"]
    L += ["\\addlinespace",
          f"Two models, different families & {ci(o['cross']['two_models_other_family'])} & {ci(o['cross']['two_models_other_family_minus_people'], True)} & "
          f"{ci(x['two_models_other_family'])} & {x['two_models_other_family']['n']} & {ci(x['two_models_other_family_minus_people'], True)} & \\\\",
          "\\bottomrule", "\\end{tabular}"]
    (out / "tab_alike.tex").write_text("\n".join(L) + "\n")

    # ---- programs that obey the ban
    b = o["ban"]
    L = ["\\begin{tabular}{lrcc}", "\\toprule", "Source & Problems & Alike & minus people who avoid it \\\\", "\\midrule"]
    for m in BMODELS:
        if m == "deepseek":
            L.append("\\addlinespace")
        L.append(f"{lab[m]} & {b['obeyok_within'][m]['n']} & {ci(b['obeyok_within'][m])} & {ci(b['obeyok_within_minus_people'][m], True)} \\\\")
    L += ["\\addlinespace", f"Two models, different families & {b['obeyok_two_models_other_family']['n']} & {ci(b['obeyok_two_models_other_family'])} & "
          f"{ci(b['obeyok_two_models_other_family_minus_people'], True)} \\\\", "\\bottomrule", "\\end{tabular}"]
    (out / "tab_obey.tex").write_text("\n".join(L) + "\n")

    # ---- appendix: the three definitions and the two measures
    L = ["\\begin{tabular}{llccccc}", "\\toprule",
         "Approach & Measure & Two people & Correct, one model (range) & minus two people (range) & Two families, correct & minus two people \\\\", "\\midrule"]
    for v, vn in VARIANTS.items():
        for kk, kn in MEASURES.items():
            o2 = S[f"{v}.{kk}"]
            c2 = o2["correct_only"]
            w = [c2["within"][m]["est"] for m in UMODELS]
            d = [c2["within_minus_people"][m] for m in UMODELS]
            L.append(f"{vn} & {kn} & {o2['within'][HUMAN]['est']:.3f} & {min(w):.3f} to {max(w):.3f} & "
                     f"+{min(x['est'] for x in d):.3f} to +{max(x['est'] for x in d):.3f} & {c2['cross']['two_models_other_family']['est']:.3f} & "
                     f"{ci(c2['cross']['two_models_other_family_minus_people'], True)} \\\\")
            N.put(f"u.{v}.{kk}.okd.minlo", f"{min(x['lo'] for x in d):+.3f}")
    L += ["\\bottomrule", "\\end{tabular}"]
    (out / "tab_variants.tex").write_text("\n".join(L) + "\n")

    # ---- appendix: all pairs of sources
    o = S["all.alike"]
    srcs = [HUMAN] + UMODELS
    short = {HUMAN: "People", "qwen05": "Q-0.5", "qwen": "Q-1.5", "qwen3b": "Q-3", "qwen7b": "Q-7", "deepseek": "D-1.3", "deepseek7b": "D-6.7"}
    L = ["\\begin{tabular}{l" + "c" * len(srcs) + "}", "\\toprule", " & " + " & ".join(short[s] for s in srcs) + " \\\\", "\\midrule"]
    for a in srcs:
        L.append(short[a] + " & " + " & ".join(f"{o['matrix'][f'{a}|{b_}']:.2f}" for b_ in srcs) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    (out / "tab_matrix.tex").write_text("\n".join(L) + "\n")

    # ---- appendix: share of a feature among people against models
    L = ["\\begin{tabular}{lrc" + "c" * len(UMODELS) + "}", "\\toprule",
         "Share among people & Pairs & People & " + " & ".join(short[m] for m in UMODELS) + " \\\\", "\\midrule"]
    for r in S["feature_curve"]:
        name = "0" if r["hi"] <= 1e-9 else f"{max(r['lo'], 0):.1f}--{r['hi']:.1f}"
        L.append(f"{name} & {r['n']} & {r['people']:.2f} & " + " & ".join(f"{r[m]:.2f}" for m in UMODELS) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    (out / "tab_curve.tex").write_text("\n".join(L) + "\n")
    top = S["feature_curve"][-1]
    N.num("curve.top.people", top["people"])
    N.num("curve.top.min", min(top[m] for m in UMODELS))
    N.num("curve.top.max", max(top[m] for m in UMODELS))
    okc = S["feature_curve_correct"][-1]
    N.num("curve.topok.min", min(okc[m]["model"] for m in UMODELS))
    N.num("curve.topok.max", max(okc[m]["model"] for m in UMODELS))


def bans(B: dict, N: Numbers, out: Path):
    rows = B["rows"]
    N.put("n.ban", str(rows[0]["n_tasks"]))
    for r in rows:
        p = f"b.{r['model']}.{r['suite']}"
        N.num(p + ".usefree", r["use_free"]), N.num(p + ".useban", r["use_ban"])
        N.num(p + ".okfree", r["ok_free"]), N.num(p + ".okban", r["ok_ban"])
        N.num(p + ".passfree", r["pass_free"]), N.num(p + ".passban", r["pass_ban"])
        N.stat(p + ".duse", r["d_use"]), N.stat(p + ".cut", r["cut"]), N.stat(p + ".dok", r["d_ok"]), N.stat(p + ".dpass", r["d_pass"])
        N.put(p + ".binds.n", str(r["binds"]["n"]))
        N.num(p + ".binds.usefree", r["binds"]["use_free"]), N.num(p + ".binds.useban", r["binds"]["use_ban"])
        N.num(p + ".binds.okfree", r["binds"]["ok_free"]), N.num(p + ".binds.okban", r["binds"]["ok_ban"])
    key = {"Qwen 1.5B": "qwen", "Qwen 3B": "qwen3b", "Qwen 7B": "qwen7b", "DeepSeek 1.3B": "deepseek", "DeepSeek 6.7B": "deepseek7b"}
    for s in B["sizes"]:
        N.stat(f"size.cut.{key[s['small']]}.{key[s['big']]}", s["cut_big_minus_small"])
        N.stat(f"size.gain.{key[s['small']]}.{key[s['big']]}", s["gain_big_minus_small"])
    small = [r for r in rows if r["model"] in ("qwen", "deepseek")]
    N.put("b.small.cut.max:p", f"{max(r['cut']['est'] for r in small):.0%}".replace("%", "\\%"))
    N.put("b.small.cut.min:p", f"{min(r['cut']['est'] for r in small):.0%}".replace("%", "\\%"))
    N.put("b.small.dok.max:s", f"{max(r['d_ok']['est'] for r in small):+.3f}")

    def table(sel, name):
        L = ["\\begin{tabular}{llccccc}", "\\toprule",
             " & & \\multicolumn{3}{c}{Uses the banned feature} & \\multicolumn{2}{c}{Correct and ban-free} \\\\",
             "\\cmidrule(lr){3-5}\\cmidrule(lr){6-7}",
             "Model & Ban placed & no ban & with ban & cut & no ban $\\rightarrow$ with ban & change \\\\", "\\midrule"]
        last = None
        for r in sel:
            if last and r["family"] != last:
                L.append("\\addlinespace")
            last = r["family"]
            L.append(f"{r['label']} & {WORD[r['suite']]} & {r['use_free']:.3f} & {r['use_ban']:.3f} & {pct(r['cut'])} & "
                     f"{r['ok_free']:.3f} $\\rightarrow$ {r['ok_ban']:.3f} & {ci(r['d_ok'], True)} \\\\")
        L += ["\\bottomrule", "\\end{tabular}"]
        (out / name).write_text("\n".join(L) + "\n")

    table([r for r in rows if r["suite"] == "sban"], "tab_ban.tex")
    table([r for r in rows if r["suite"] != "sban"], "tab_wording.tex")

    L = ["\\begin{tabular}{llrcc}", "\\toprule",
         "Model & Ban placed & Problems & Uses: no ban $\\rightarrow$ ban & Correct and ban-free: no ban $\\rightarrow$ ban \\\\", "\\midrule"]
    for r in rows:
        b = r["binds"]
        L.append(f"{r['label']} & {WORD[r['suite']]} & {b['n']} & {b['use_free']:.3f} $\\rightarrow$ {b['use_ban']:.3f} & "
                 f"{b['ok_free']:.3f} $\\rightarrow$ {b['ok_ban']:.3f} \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    (out / "tab_binds.tex").write_text("\n".join(L) + "\n")


def training(root: Path, N: Numbers, out: Path):
    fams = {"qwen": "000528", "deepseek": "000525"}
    R = {f: json.loads((root / f"analysis/regime_bans/{f}.hwide_step-{s}__{f}.hnarrow_step-{s}.json").read_text()) for f, s in fams.items()}

    def d(x):
        return {"est": x["diff"], "lo": x["lo"], "hi": x["hi"], "n": x["n"]}

    rows = [("Distinct approaches among 20 correct programs", lambda r: d(r["py"]["distinct_approach"]), "distinct"),
            ("Correct, no ban (pass@1)", lambda r: d(r["py"]["pass@1"]), "pass"),
            ("Correct and ban-free, with the ban", lambda r: d(r["suites"]["sban"]["b_minus_a"]["success"]), "success"),
            ("Cost of the ban beyond a harmless one", lambda r: d(r["suites"]["sban"]["b_minus_a"]["cost_vs_self"]), "cost")]
    L = ["\\begin{tabular}{lcc}", "\\toprule", "Uniform minus varied training solutions & Qwen 1.5B & DeepSeek 1.3B \\\\", "\\midrule"]
    for name, f, key in rows:
        L.append(f"{name} & " + " & ".join(ci(f(R[fam]), True) for fam in fams) + " \\\\")
        for fam in fams:
            N.stat(f"t.{fam}.{key}", f(R[fam]))
    L += ["\\bottomrule", "\\end{tabular}"]
    (out / "tab_train.tex").write_text("\n".join(L) + "\n")
    for fam in fams:
        for side, run in (("wide", R[fam]["a"]), ("narrow", R[fam]["b"])):
            N.num(f"t.{fam}.{side}.violated", R[fam]["suites"]["sban"]["runs"][run]["violated"])
            N.num(f"t.{fam}.{side}.success", R[fam]["suites"]["sban"]["runs"][run]["success"])
        N.put(f"t.{fam}.distinct.n", str(R[fam]["py"]["distinct_approach"]["n"]))


def extras(root: Path, N: Numbers, out: Path):
    """The earlier regression (diversity as a predictor of success under a ban) and the list of bans."""
    R = json.loads((root / "analysis/ban_regression/summary.json").read_text())
    m = R["models"]["sban prompted"]
    N.put("reg.n", str(m["n_obs"]))
    N.put("reg.conditions", str(len(R["conditions"])))
    for k, c in m["coef"].items():
        if k != "intercept":
            N.stat("reg." + k.replace(" ", "_").replace("@", "at"), {"est": c["b"], "lo": c["lo"], "hi": c["hi"]})
    count: dict = {}
    for line in (root / "tasks/sban.jsonl").read_text().splitlines():
        b_ = json.loads(line)["ban"]
        count.setdefault(b_["phrase"], [0, []])[0] += 1
        count[b_["phrase"]][1].append(b_["human_use"])
    L = ["\\begin{tabular}{p{0.42\\columnwidth}rr}", "\\toprule", "Sentence added to the prompt & Problems & People using it \\\\", "\\midrule"]
    for phrase, (n, use) in sorted(count.items(), key=lambda kv: -kv[1][0]):
        L.append(f"\\textit{{{phrase}}} & {n} & {sum(use) / len(use):.0%} \\\\".replace("%", "\\%").replace("_", "\\_"))
    L += ["\\bottomrule", "\\end{tabular}"]
    (out / "tab_bans.tex").write_text("\n".join(L) + "\n")
    N.put("bans.kinds", str(len(count)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="results")
    ap.add_argument("--out", default="paper/generated")
    a = ap.parse_args()
    root, out = Path(a.root), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    N = Numbers()
    uniformity(json.loads((root / "analysis/uniformity/uniformity.json").read_text()), N, out)
    bans(json.loads((root / "analysis/ban_following/summary.json").read_text()), N, out)
    training(root, N, out)
    extras(root, N, out)
    (out / "numbers.tex").write_text(N.tex())
    print(f"{len(N.v)} numbers and {len(list(out.glob('tab_*.tex')))} tables written to {out}")


if __name__ == "__main__":
    main()
