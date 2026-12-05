from collapse.execute import passes, run_python, same_output

TESTS = [{"input": "3\n1 2 3\n", "output": "6\n"}, {"input": "1\n5\n", "output": "5\n"}]


def test_correct_and_wrong():
    assert passes("n=int(input());print(sum(map(int,input().split())))", TESTS)
    assert not passes("n=int(input());print(n)", TESTS)
    assert not passes("syntax error here", TESTS)
    assert not passes(None, TESTS)


def test_timeout_and_memory():
    st, _ = run_python("while True: pass", "", timeout=1.0)
    assert st == "timeout"
    st, _ = run_python("x = bytearray(4 << 30)", "", timeout=5, mem_mb=512)
    assert st == "error"


def test_output_comparison():
    assert same_output("1 2\n3", "1 2 3\n")
    assert same_output("0.3333333", "0.33333333")
    assert not same_output("1", "2")
    assert not same_output("10", "10.5")
    assert not same_output("1 2", "1")


def test_isolated_cwd():
    st, out = run_python("import os;print(len(os.listdir('.')))", "")
    assert st == "ok" and out.strip() in {"1", "2"}  # main.py (+ stdout file)
