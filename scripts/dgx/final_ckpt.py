"""Print <model>/<ckpt> for each regime whose SFT run has finished: the checkpoint saved at the
last optimizer step (train_meta.json step == total, with a DONE marker). An interrupted run
also leaves finished checkpoints along the way; those are never picked.

  python3 scripts/dgx/final_ckpt.py <ckpt_root> deepseek.hwide deepseek.hnarrow

Prints one line per finished regime and exits 1 if any regime has not finished.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def final(d: Path) -> str | None:
    for meta in sorted(d.glob("step-*/train_meta.json"), reverse=True):
        m = json.loads(meta.read_text())
        if m.get("step") is not None and m.get("step") == m.get("total") and (meta.parent / "DONE").exists():
            return meta.parent.name
    return None


if __name__ == "__main__":
    root, models = Path(sys.argv[1]), sys.argv[2:]
    missing = 0
    for m in models:
        c = final(root / "py" / m)
        if c:
            print(f"{m}/{c}")
        else:
            missing += 1
    sys.exit(1 if missing else 0)
