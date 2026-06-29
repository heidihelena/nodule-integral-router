from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nodule_integral.conditions import condition_matches
from nodule_integral.rules import load_rule_file
from nodule_integral.schema import NoduleCase


@dataclass(frozen=True)
class TriggerResult:
    name: str
    rationale: str
    effects: dict[str, Any]


def evaluate_triggers(case: NoduleCase, rules_dir: Path | None = None) -> list[TriggerResult]:
    rules = load_rule_file("triggers.yaml", rules_dir)
    context = case.to_context()
    active: list[TriggerResult] = []

    for name, rule in rules.get("triggers", {}).items():
        if condition_matches(rule["condition"], context):
            active.append(
                TriggerResult(
                    name=name,
                    rationale=rule.get("rationale", name.replace("_", " ")),
                    effects=rule.get("effects", {}),
                )
            )

    return active
