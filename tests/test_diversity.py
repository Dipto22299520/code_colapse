import math

from collapse.diversity.features import BANS, describe, describe_sql, violates
from collapse.diversity.metrics import HumanSpace, task_diversity

SORT_A = "n=int(input())\na=list(map(int,input().split()))\na.sort()\nprint(a[-1])"
SORT_B = "k=int(input())\nxs=list(map(int,input().split()))\nxs.sort()\nprint(xs[-1])"
MAX = "input()\nprint(max(map(int,input().split())))"
LOOP = "input()\nbest=-10**18\nfor v in map(int,input().split()):\n    if v>best: best=v\nprint(best)"
RECUR = """
import sys
def f(i, a):
    if i == len(a):
        return -10**18
    r = f(i + 1, a)
    return a[i] if a[i] > r else r
input()
print(f(0, list(map(int, input().split()))))
"""
NP = "import numpy as np\ninput()\nprint(np.max(np.array(input().split(), dtype=int)))"
FROM = "from collections import Counter as C\nprint(C(input()).most_common(1)[0][0])"


def test_renaming_does_not_change_ast_hash():
    assert describe(SORT_A)["ast_hash"] == describe(SORT_B)["ast_hash"]
    assert describe(SORT_A)["ast_hash"] != describe(MAX)["ast_hash"]


def test_features():
    assert "c:sort" in describe(SORT_A)["approach"]
    assert "c:maxmin" in describe(MAX)["approach"]
    assert {"c:for"} <= set(describe(LOOP)["approach"])
    assert "c:recursion" in describe(RECUR)["approach"]
    np_f = describe(NP)["approach"]
    assert "m:numpy" in np_f and "f:numpy.max" in np_f
    assert "f:collections.Counter" in describe(FROM)["approach"] and "c:dict" in describe(FROM)["approach"]
    # boilerplate stays out of the approach set
    assert "b:input" not in describe(SORT_A)["approach"] and "b:input" in describe(SORT_A)["features"]


def test_unparsable():
    d = describe("def (:")
    assert d["approach"] == [] and d["ast_hash"].startswith("unparsable")


def test_bans_are_detectable():
    assert violates(set(describe(SORT_A)["approach"]), "c:sort")
    assert not violates(set(describe(LOOP)["approach"]), "c:sort")
    assert all(f.split(":")[0] in {"c", "b", "a", "m"} for f in BANS)


def _progs(*codes):
    return [describe(c) for c in codes]


def test_human_space_and_coverage():
    humans = [frozenset(describe(c)["approach"]) for c in [SORT_A] * 6 + [MAX] * 3 + [RECUR]]
    hs = HumanSpace(humans, tau=0.7, rare=0.15)
    assert len(hs.leaders) == 3 and abs(sum(hs.mass) - 1) < 1e-9
    assert hs.mass[0] == 0.6
    collapsed = task_diversity(_progs(*[SORT_B] * 5), hs, m=5, reps=1, alpha=0.5, seed=0)
    spread = task_diversity(_progs(SORT_B, SORT_B, MAX, MAX, RECUR), hs, m=5, reps=1, alpha=0.5, seed=0)
    assert collapsed["distinct_approach"] == 1 and spread["distinct_approach"] == 3
    assert collapsed["mass_coverage"] == 0.6 and math.isclose(spread["mass_coverage"], 1.0)
    assert spread["kl_human_model"] < collapsed["kl_human_model"]
    assert spread["rare_recall"] > collapsed["rare_recall"]


def test_rarefaction():
    assert task_diversity(_progs(SORT_A, MAX), None, m=5, reps=3, alpha=0.5, seed=0) is None
    d = task_diversity(_progs(*([SORT_A] * 30 + [MAX] * 30)), None, m=10, reps=20, alpha=0.5, seed=0)
    assert 1 <= d["distinct_approach"] <= 2


def test_sql_features():
    a = describe_sql("SELECT name FROM t WHERE x = 3 ORDER BY y DESC LIMIT 1")
    b = describe_sql("SELECT name FROM t WHERE y = (SELECT MAX(y) FROM t)")
    assert a["ast_hash"] != b["ast_hash"]
    assert set(a["approach"]) != set(b["approach"])
    assert describe_sql("SELECT a FROM t WHERE x = 3")["ast_hash"] == describe_sql("SELECT a FROM t WHERE x = 7")["ast_hash"]
