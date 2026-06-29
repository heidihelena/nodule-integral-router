from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def condition_matches(
    condition: Mapping[str, Any],
    context: Mapping[str, Any],
    active_triggers: set[str] | None = None,
    metrics: Mapping[str, Any] | None = None,
) -> bool:
    active_triggers = active_triggers or set()
    metrics = metrics or {}

    if "all" in condition:
        return all(
            condition_matches(item, context, active_triggers, metrics) for item in condition["all"]
        )
    if "any" in condition:
        return any(
            condition_matches(item, context, active_triggers, metrics) for item in condition["any"]
        )
    if "not" in condition:
        return not condition_matches(condition["not"], context, active_triggers, metrics)
    if "trigger" in condition:
        return condition["trigger"] in active_triggers
    if "metric" in condition:
        left = metrics.get(condition["metric"])
        return compare(left, condition.get("op", "=="), condition.get("value"))
    if "field" in condition:
        left = context.get(condition["field"])
        return compare(left, condition.get("op", "=="), condition.get("value"))
    raise ValueError(f"Unsupported condition: {condition}")


def compare(left: Any, op: str, right: Any = None) -> bool:
    if op in {"exists", "present"}:
        return left not in (None, "", [])
    if op in {"missing", "absent"}:
        return left in (None, "", [])
    if op == "is_true":
        return left is True
    if op == "is_false":
        return left is False
    if op == "==":
        return left == right
    if op == "!=":
        return left != right
    if op == "in":
        return left in right
    if op == "not_in":
        return left not in right
    if op == "contains":
        return bool(left) and right in left
    if op == "contains_any":
        return bool(left) and any(item in left for item in right)
    if left is None:
        return False
    if op == ">":
        return left > right
    if op == ">=":
        return left >= right
    if op == "<":
        return left < right
    if op == "<=":
        return left <= right
    raise ValueError(f"Unsupported operator: {op}")
