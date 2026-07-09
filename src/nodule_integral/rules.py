from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import yaml

RULE_FILE_GLOB = "*.yaml"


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


def ruleset_fingerprint(rules_dir: Path | None = None) -> dict[str, str]:
    """Return a deterministic fingerprint for the prototype routing ruleset.

    The hash identifies the local YAML routing contract used for auditability.
    It is not a clinical guideline version and does not imply validation.
    """

    root = rules_dir or default_rules_dir()
    digest = hashlib.sha256()
    for path in sorted(root.glob(RULE_FILE_GLOB)):
        digest.update(path.name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return {
        "algorithm": "sha256",
        "value": digest.hexdigest(),
    }
