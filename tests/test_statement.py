from pathlib import Path

from collapse.data.statement import is_usable, sample_tests, to_text

FIX = Path(__file__).parent / "fixtures"


def page(name):
    return (FIX / name).read_text(encoding="utf-8")


def test_atcoder_samples_and_text():
    p = page("p03612.html")
    tests = sample_tests(p)
    assert len(tests) == 4
    assert tests[0] == {"input": "5\n1 4 3 5 2\n", "output": "2\n"}
    text = to_text(p)
    assert "Problem Statement" in text and "<var>" not in text
    assert is_usable(p, text)


def test_aoj_english_headings_japanese_body():
    p = page("p00125.html")
    tests = sample_tests(p)
    assert len(tests) == 1 and tests[0]["output"].startswith("1\n70\n")
    assert not is_usable(p, to_text(p))  # statement body is Japanese


def test_three_samples():
    assert len(sample_tests(page("p02642.html"))) == 3
