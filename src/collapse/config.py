"""Configuration and the on-disk layout. Every path the pipeline uses is defined here."""
from __future__ import annotations

import os
from pathlib import Path

import yaml

DEFAULTS = Path(__file__).with_name("default.yaml")


class Cfg(dict):
    """Nested dict with attribute access."""

    def __getattr__(self, k):
        try:
            v = self[k]
        except KeyError as e:
            raise AttributeError(k) from e
        return Cfg(v) if isinstance(v, dict) else v


REPLACE = {"models"}  # replaced as a whole, so models can be added or dropped


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        if k not in base:
            raise KeyError(f"unknown config key: {k}")
        nested = isinstance(v, dict) and isinstance(base[k], dict) and k not in REPLACE
        out[k] = _merge(base[k], v) if nested else v
    return out


def load(path: str | None = None) -> Cfg:
    cfg = yaml.safe_load(DEFAULTS.read_text())
    if path:
        cfg = _merge(cfg, yaml.safe_load(Path(path).read_text()) or {})
    if os.environ.get("COLLAPSE_ROOT"):
        cfg["root"] = os.environ["COLLAPSE_ROOT"]
    if os.environ.get("COLLAPSE_CKPT_ROOT"):
        cfg["ckpt_root"] = os.environ["COLLAPSE_CKPT_ROOT"]
    return Cfg(cfg)


def family(model: str) -> str:
    """'qwen.hnarrow' is the tuning regime 'hnarrow' of the model key 'qwen'."""
    return model.split(".")[0]


def hub(cfg: Cfg, model: str) -> str:
    """Released weights a model key (or one of its regimes) starts from."""
    return cfg.models[family(model)]


def style(cfg: Cfg, model: str) -> str:
    """'completion' for pretrained models (and the instruct-with-completion control), else 'chat'."""
    return "completion" if family(model) in (cfg.get("completion") or []) else "chat"


class Paths:
    """
    <root>/codenet/           ingested CodeNet (metadata, descriptions, python submissions)
    <root>/tasks/             eval.jsonl, humans.jsonl.gz, sft_train.jsonl, sql_*.jsonl
    <root>/runs/<suite>/<model>/<ckpt>/   greedy, samples, judged, metrics, scores
    <root>/report/            csv tables and figures
    <ckpt_root>/<suite>/<model>/<ckpt>/   model weights

    suite is "py" (main), "sql" (control) or "ban" (cost experiment, sampled from py weights).
    ckpt is "base", "step-000123" or "interp-0.50".
    """

    def __init__(self, cfg: Cfg):
        self.root = Path(cfg.root).expanduser()
        self.ckpt_root = Path(cfg.ckpt_root).expanduser() if cfg.ckpt_root else self.root / "ckpt"
        self.codenet = Path(cfg.codenet["dir"]).expanduser() if cfg.codenet.get("dir") else self.root / "codenet"
        self.bird = self.root / "bird"
        self.tasks = self.root / "tasks"
        self.report = self.root / "report"

    def run(self, suite: str, model: str, ckpt: str) -> Path:
        return self.root / "runs" / suite / model / ckpt

    def runs(self, suite: str, model: str) -> list[Path]:
        d = self.root / "runs" / suite / model
        return sorted(p for p in d.iterdir() if p.is_dir()) if d.exists() else []

    def weights(self, cfg: Cfg, suite: str, model: str, ckpt: str) -> str:
        """Hub id for the base model, local directory for everything else."""
        if ckpt == "base":
            return hub(cfg, model)
        d = self.ckpt_root / suite / model / ckpt
        if not (d / "DONE").exists():
            raise FileNotFoundError(f"no finished checkpoint at {d}")
        return str(d)

    def models(self, suite: str, cfg: Cfg) -> list[str]:
        """Model keys and regimes ('qwen', 'qwen.hnarrow', ...) that have runs in a suite."""
        d = self.root / "runs" / suite
        names = sorted(p.name for p in d.iterdir() if p.is_dir()) if d.exists() else []
        return [m for m in names if family(m) in cfg.models]

    def ckpt_dir(self, suite: str, model: str, ckpt: str) -> Path:
        return self.ckpt_root / suite / model / ckpt
