import numpy as np

from collapse import calibration as cal
from collapse import prompts


def test_ece_perfect_and_bad():
    assert cal.ece([0.0, 1.0], [0, 1]) == 0.0
    assert abs(cal.ece([0.9] * 10, [0] * 10) - 0.9) < 1e-9


def test_pass_at_k():
    assert cal.pass_at_k(10, 0, 1) == 0.0
    assert abs(cal.pass_at_k(10, 3, 1) - 0.3) < 1e-9
    assert cal.pass_at_k(10, 3, 8) == 1.0


def test_temperature_scaling_improves_overconfidence():
    rng = np.random.default_rng(0)
    temps = [0.5, 1.0, 2.0, 4.0]
    lp = rng.uniform(-2, -0.01, 400)  # log-confidence at T=1
    conf = np.exp(np.outer(lp, [1 / t for t in temps]))  # crude: higher T, less confident
    y = rng.random(400) < np.exp(lp) ** 3  # true accuracy well below confidence
    r = cal.temperature_scaling(conf, temps, y)
    assert r["T"] < 1.0 and r["ece_after"] < r["ece_before"]


def test_extract_code():
    assert prompts.extract_code("Sure:\n```python\nprint(1)\n```\nDone") == "print(1)"
    assert prompts.extract_code("```python\nprint(1)\nprint(2") == "print(1)\nprint(2"  # cut off
    assert prompts.extract_code("print(3)") == "print(3)"
    assert prompts.extract_code("```\n\n```") is None
    assert prompts.extract_sql("```sql\nSELECT 1;\n```") == "SELECT 1"


def test_prompt_with_ban():
    t = {"statement": "Add two numbers.", "ban": {"phrase": "Do not sort."}}
    text = prompts.messages(t)[0]["content"]
    assert "Constraint: Do not sort." in text and text.endswith("Add two numbers.")
