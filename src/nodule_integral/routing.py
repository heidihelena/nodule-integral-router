from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nodule_integral.conditions import condition_matches
from nodule_integral.rules import load_rule_file
from nodule_integral.schema import NoduleCase
from nodule_integral.scoring import ScoreResult
from nodule_integral.triggers import TriggerResult


@dataclass(frozen=True)
class RouteDecision:
    route: str
    matched_rule: str
    rationale: str


def route_case(
    case: NoduleCase,
    triggers: list[TriggerResult],
    scores: ScoreResult,
    rules_dir: Path | None = None,
) -> RouteDecision:
    rules = load_rule_file("routing.yaml", rules_dir)
    context = case.to_context()
    active_triggers = {trigger.name for trigger in triggers}
    metrics = scores.metrics() | {"missing_core_fields": context["missing_core_fields"]}

    for route_name, route_rule in rules["routes"].items():
        if _route_matches(route_rule, context, active_triggers, metrics):
            return RouteDecision(
                route=route_name,
                matched_rule=route_rule.get("name", route_name),
                rationale=route_rule.get("rationale", route_name.replace("_", " ")),
            )

    return RouteDecision(
        route="manual_review",
        matched_rule="fallback_manual_review",
        rationale="No explicit route matched; manual review is the conservative fallback.",
    )


def _route_matches(
    route_rule: dict[str, Any],
    context: dict[str, Any],
    active_triggers: set[str],
    metrics: dict[str, Any],
) -> bool:
    if "if_any" in route_rule:
        return any(
            condition_matches(condition, context, active_triggers, metrics)
            for condition in route_rule["if_any"]
        )
    if "if_all" in route_rule:
        return all(
            condition_matches(condition, context, active_triggers, metrics)
            for condition in route_rule["if_all"]
        )
    raise ValueError(f"Route has no condition block: {route_rule}")
