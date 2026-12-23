"""Ban-following training data: the three files differ only in the ban sentence."""
from collections import Counter

from collapse import config, prompts
from collapse.data import ban_pairs
from collapse.diversity.features import BANS
from collapse.io import read_jsonl, write_jsonl

FEATS = [f for f in BANS if f != "b:all"]


def test_mention_counts_as_use():
    assert "c:maxmin" in ban_pairs.used_features("print(*map(max, [[1, 2]]))", FEATS)
    assert "c:maxmin" not in ban_pairs.used_features("print(1)", FEATS)


def test_deal_is_maximal():
    # greedy would give row 0 'a' and leave row 1 without a feature
    assert ban_pairs.deal([{"a", "b"}, {"a"}], Counter("ab")) == ["b", "a"]
    assert ban_pairs.deal([{"a"}, {"a"}], Counter("a")).count(None) == 1


def test_build(tmp_path):
    ways = {"max": "print(max(a, b))", "if": "if a > b:\n    print(a)\nelse:\n    print(b)",
            "math": "import math\nprint(math.gcd(a, b))", "gcd": "while b:\n    a, b = b, a % b\nprint(a)"}
    rows = []
    for i in range(12):
        words = " ".join(f"w{i}x{j}" for j in range(30))
        for w in (("max", "if") if i % 2 else ("math", "gcd")):
            for k in range(2):
                t = {"statement": words}
                rows.append({"task_id": f"t{i}", "messages": prompts.messages(t),
                             "response": prompts.response(t, f"a, b = map(int, input().split())\nz = {k}\n{ways[w]}")})
    write_jsonl(tmp_path / "sft_train.jsonl", rows)
    copy = " ".join(f"w3x{j}" for j in range(30))
    write_jsonl(tmp_path / "eval.jsonl", [{"task_id": "e", "statement": copy}])
    info = ban_pairs.build(tmp_path, config.load())
    assert info["near_copies_dropped"] == ["t3"]
    assert info["bans_paired"] == info["bans_trivial"] and "c:while" not in info["bans_paired"]
    pair, triv, plain = (list(read_jsonl(tmp_path / f"sft_{n}.jsonl")) for n in ("banpair", "bantriv", "banplain"))
    assert len(pair) == len(triv) == len(plain) == info["rows_per_file"] > 0
    for a, b, c in zip(pair, triv, plain):
        assert a["task_id"] == b["task_id"] == c["task_id"] and a["response"] == b["response"] == c["response"]
        used = ban_pairs.used_features(prompts.extract_code(a["response"]), FEATS)
        assert c["ban"] is None
        if a["ban"]:
            assert a["ban"] not in used and b["ban"] not in used and a["ban"] != b["ban"]
            assert BANS[a["ban"]] in a["messages"][-1]["content"]
        else:
            assert a["contrast"] in used and a["messages"] == b["messages"] == c["messages"]
