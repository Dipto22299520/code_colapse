"""Ingest + task building on a miniature archive laid out like Project_CodeNet.tar.gz."""
import io
import tarfile
from pathlib import Path

import yaml

from collapse import cli
from collapse.io import read_jsonl

FIX = Path(__file__).parent / "fixtures"
HEADER = "submission_id,problem_id,user_id,date,language,original_language,filename_ext,status,cpu_time,memory,code_size,accuracy\n"
# p02642: count i such that no other A_j divides A_i. p03612: min adjacent swaps for p_i != i.
GOOD = {
    "p02642": """
n=int(input());a=list(map(int,input().split()))
M=max(a)+1;c=[0]*M
for x in a: c[x]+=1
bad=[False]*M
for x in set(a):
    for y in range(2*x,M,x): bad[y]=True
print(sum(1 for x in a if not bad[x] and c[x]==1))
""",
    "p03612": """
n=int(input());p=list(map(int,input().split()))
i=0;r=0
while i<n:
    if p[i]==i+1:
        r+=1;i+=2
    else:
        i+=1
print(r)
""",
}


def _add(tar, name, text):
    data = text.encode()
    info = tarfile.TarInfo(name)
    info.size = len(data)
    tar.addfile(info, io.BytesIO(data))


def make_archive(path, n_users=8):
    with tarfile.open(path, "w:gz") as tar:
        for pid in ("p02642", "p03612", "p00125"):
            _add(tar, f"Project_CodeNet/problem_descriptions/{pid}.html", (FIX / f"{pid}.html").read_text())
        for pid, good in GOOD.items():
            rows = []
            for u in range(n_users):
                sid = f"s{pid[1:]}{u:03d}"
                rows.append(f"{sid},{pid},u{u},0,Python,Python (3.8.2),py,Accepted,0,0,0,1/1\n")
                _add(tar, f"Project_CodeNet/data/{pid}/Python/{sid}.py", good)
            rows.append(f"sx{pid},{pid},u99,0,Python,Python (2.7.6),py,Accepted,0,0,0,1/1\n")
            rows.append(f"sy{pid},{pid},u98,0,C++,C++14 (GCC 5.4.1),cpp,Accepted,0,0,0,1/1\n")
            _add(tar, f"Project_CodeNet/data/{pid}/Python/sx{pid}.py", "print 1")
            _add(tar, f"Project_CodeNet/metadata/{pid}.csv", HEADER + "".join(rows))
        _add(tar, "Project_CodeNet/derived/input_output/data/p02642/input.txt", "4\n2 3 4 6\n")
        _add(tar, "Project_CodeNet/derived/input_output/data/p02642/output.txt", "2\n")


def test_ingest_and_build(tmp_path):
    arc = tmp_path / "mini.tar.gz"
    make_archive(arc)
    cfgp = tmp_path / "c.yaml"
    cfgp.write_text(yaml.safe_dump({"root": str(tmp_path / "w"), "tasks": {
        "n_eval": 1, "min_human": 5, "max_human": 10, "n_train": 5, "train_min_human": 5,
        "train_solutions": 2, "eval_oversample": 3.0}}))
    cli.main(["ingest-codenet", "--source", str(arc), "--config", str(cfgp)])
    cli.main(["build-tasks", "--config", str(cfgp)])
    ev = list(read_jsonl(tmp_path / "w/tasks/eval.jsonl"))
    hum = list(read_jsonl(tmp_path / "w/tasks/humans.jsonl.gz"))
    tr = list(read_jsonl(tmp_path / "w/tasks/sft_train.jsonl"))
    assert len(ev) == 1 and ev[0]["task_id"] in GOOD
    assert len(ev[0]["tests"]) >= 3 and ev[0]["n_human"] == 8  # Python 2 and C++ excluded
    assert len(hum[0]["solutions"]) == 8
    other = (set(GOOD) - {ev[0]["task_id"]}).pop()
    assert {r["task_id"] for r in tr} == {other} and len(tr) == 2  # p00125 is Japanese
    assert tr[0]["response"].startswith("```python\n")


def test_build_regimes(tmp_path):
    """Plan v2 data step on the miniature archive: every human solution is the same program,
    so no problem has enough clusters for H-wide, but the training problems get tests."""
    arc = tmp_path / "mini.tar.gz"
    make_archive(arc)
    cfgp = tmp_path / "c.yaml"
    cfgp.write_text(yaml.safe_dump({"root": str(tmp_path / "w"), "tasks": {
        "n_eval": 1, "min_human": 5, "max_human": 10, "n_train": 5, "train_min_human": 5,
        "train_solutions": 2, "eval_oversample": 3.0}}))
    cli.main(["ingest-codenet", "--source", str(arc), "--config", str(cfgp)])
    cli.main(["build-tasks", "--config", str(cfgp)])
    cli.main(["build-regimes", "--config", str(cfgp)])
    t = tmp_path / "w/tasks"
    assert list(read_jsonl(t / "sft_hwide.jsonl")) == [] and (t / "sft_hnarrow.jsonl").exists()
    train_ids = {r["task_id"] for r in read_jsonl(t / "sft_train.jsonl")}
    rows = list(read_jsonl(t / "train_eval.jsonl"))
    assert rows and {r["task_id"] for r in rows} <= train_ids
    assert all(len(r["tests"]) >= 2 and r["statement"] for r in rows)
