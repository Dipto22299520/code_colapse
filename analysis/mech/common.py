"""Seed and run log shared by every mechanism step."""
from __future__ import annotations

import json
import platform
import random
import sys
import time
from pathlib import Path

SEED = 0  # the one fixed seed for every mechanism run; override only with --seed, and it is logged


def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def log_run(out_dir: Path, step: str, *, seed: int, layers, token_position: str,
            steering_strength=None, **extra) -> dict:
    """Append one record to <out_dir>/runs_log.jsonl. `layers` and `token_position` are
    required for every run, and `steering_strength` is null when nothing is steered."""
    rec = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "step": step, "seed": seed,
           "layers": layers, "token_position": token_position, "steering_strength": steering_strength,
           "argv": sys.argv, "python": platform.python_version()} | extra
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "runs_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, default=str) + "\n")
    return rec
