from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REQUIRED_KEYS = {
    "active_triggers",
    "clinical_risk_burden",
    "evidence_confidence",
    "exception_burden",
    "route",
    "audit_flags",
    "rationale",
    "safety_boundary",
    "not_a_diagnosis",
}

ALLOWED_ROUTES = {
    "routine_follow_up",
    "manual_review",
    "specialist_review",
    "blocked_review",
}


def validate(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED_KEYS - payload.keys()
    if missing:
        errors.append(f"missing keys: {', '.join(sorted(missing))}")
    if payload.get("route") not in ALLOWED_ROUTES:
        errors.append(f"invalid route: {payload.get('route')}")
    if payload.get("safety_boundary") != "research_sandbox_not_diagnostic":
        errors.append("invalid safety_boundary")
    if payload.get("not_a_diagnosis") is not True:
        errors.append("not_a_diagnosis must be true")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_output.py result.json", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    errors = validate(payload)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
