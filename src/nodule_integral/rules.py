from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def default_rules_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "rules"


def load_rule_file(name: str, rules_dir: Path | None = None) -> dict[str, Any]:
    root = rules_dir or default_rules_dir()
    path = root / name
    with path.open("r", encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle)
    if not isinstance(loaded, dict):
        raise ValueError(f"Rule file did not contain a mapping: {path}")
    return loaded
