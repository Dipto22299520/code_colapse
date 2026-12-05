import pytest


@pytest.fixture(autouse=True)
def _isolate_from_real_runs(monkeypatch):
    """Tests must never read or write the real Drive folders set for a Colab session."""
    monkeypatch.delenv("COLLAPSE_ROOT", raising=False)
    monkeypatch.delenv("COLLAPSE_CKPT_ROOT", raising=False)
