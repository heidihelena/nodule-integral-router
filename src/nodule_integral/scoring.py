from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nodule_integral.conditions import condition_matches
from nodule_integral.rules import load_rule_file
from nodule_integral.schema import NoduleCase
from nodule_integral.triggers import TriggerResult


@dataclass(frozen=True)
class ScoreContribution:
    name: str
    value: float
    rationale: str


@dataclass(frozen=True)
class ScoreResult:
    clinical_risk_burden: int
    evidence_confidence: float
    exception_burden: int
    clinical_contributions: list[ScoreContribution] = field(default_factory=list)
    evidence_contributions: list[ScoreContribution] = field(default_factory=list)
    exception_contributions: list[ScoreContribution] = field(default_factory=list)

    def metrics(self) -> dict[str, Any]:
        return {
            "clinical_risk_burden": self.clinical_risk_burden,
            "evidence_confidence": self.evidence_confidence,
            "exception_burden": self.exception_burden,
        }


def score_case(
    case: NoduleCase,
    triggers: list[TriggerResult],
    rules_dir: Path | None = None,
) -> ScoreResult:
    rules = load_rule_file("scoring.yaml", rules_dir)
    context = case.to_context()
    active_triggers = {trigger.name for trigger in triggers}

    clinical = _sum_points(rules["clinical_risk_burden"]["rules"], context, active_triggers)
    evidence = _sum_weights(rules["evidence_confidence"]["rules"], context, active_triggers)
    exceptions = _sum_points(rules["exception_burden"]["rules"], context, active_triggers)

    clinical_value = int(sum(item.value for item in clinical))
    evidence_value = round(min(1.0, max(0.0, sum(item.value for item in evidence))), 2)
    exception_value = int(sum(item.value for item in exceptions))

    cap = rules["evidence_confidence"].get("cap_if_missing_core_fields")
    if cap is not None and context["missing_core_fields"]:
        evidence_value = min(evidence_value, float(cap))
    cap = rules["evidence_confidence"].get("cap_if_unknown_growth_status")
    if cap is not None and context["growth_status_unknown"]:
        evidence_value = min(evidence_value, float(cap))

    return ScoreResult(
        clinical_risk_burden=clinical_value,
        evidence_confidence=evidence_value,
        exception_burden=exception_value,
        clinical_contributions=clinical,
        evidence_contributions=evidence,
        exception_contributions=exceptions,
    )


def _sum_points(
    rules: list[dict[str, Any]],
    context: dict[str, Any],
    active_triggers: set[str],
) -> list[ScoreContribution]:
    return [
        ScoreContribution(
            name=rule["name"],
            value=float(rule["points"]),
            rationale=rule.get("rationale", rule["name"].replace("_", " ")),
        )
        for rule in rules
        if condition_matches(rule["condition"], context, active_triggers)
    ]


def _sum_weights(
    rules: list[dict[str, Any]],
    context: dict[str, Any],
    active_triggers: set[str],
) -> list[ScoreContribution]:
    return [
        ScoreContribution(
            name=rule["name"],
            value=float(rule["weight"]),
            rationale=rule.get("rationale", rule["name"].replace("_", " ")),
        )
        for rule in rules
        if condition_matches(rule["condition"], context, active_triggers)
    ]
