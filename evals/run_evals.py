from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nodule_integral.report import evaluate_case

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / "evals" / "cases.json"
DEFAULT_REPORT = ROOT / "evals" / "latest_report.md"


@dataclass(frozen=True)
class EvalOutcome:
    case_id: str
    category: str
    passed: bool
    failures: list[str]
    result: dict[str, Any]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run router eval cases.")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on any failed eval.")
    args = parser.parse_args()

    cases = load_cases(args.cases)
    outcomes = [run_case(item) for item in cases]
    print_console_summary(outcomes)
    write_markdown_report(outcomes, args.report)
    return 1 if args.strict and any(not outcome.passed for outcome in outcomes) else 0


def load_cases(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        loaded = json.load(handle)
    if not isinstance(loaded, list):
        raise ValueError("eval cases file must contain a JSON list")
    return loaded


def run_case(item: dict[str, Any]) -> EvalOutcome:
    result = evaluate_case(item["case"])
    failures = check_expectations(result, item["expect"])
    return EvalOutcome(
        case_id=item["id"],
        category=item["category"],
        passed=not failures,
        failures=failures,
        result=result,
    )


def check_expectations(result: dict[str, Any], expected: dict[str, Any]) -> list[str]:
    failures: list[str] = []
    if (route := expected.get("route")) and result["route"] != route:
        failures.append(f"route expected {route!r}, got {result['route']!r}")

    for trigger in expected.get("required_triggers", []):
        if trigger not in result["active_triggers"]:
            failures.append(f"missing trigger {trigger!r}")
    for trigger in expected.get("forbidden_triggers", []):
        if trigger in result["active_triggers"]:
            failures.append(f"forbidden trigger present {trigger!r}")

    for flag in expected.get("required_audit_flags", []):
        if flag not in result["audit_flags"]:
            failures.append(f"missing audit flag {flag!r}")
    for field_name in expected.get("required_missing_core_fields", []):
        if field_name not in result["missing_core_fields"]:
            failures.append(f"missing core field not reported {field_name!r}")

    check_min(failures, result, expected, "clinical_risk_burden")
    check_max(failures, result, expected, "clinical_risk_burden")
    check_min(failures, result, expected, "evidence_confidence")
    check_max(failures, result, expected, "evidence_confidence")
    check_min(failures, result, expected, "exception_burden")
    check_max(failures, result, expected, "exception_burden")

    if (
        "not_a_diagnosis" in expected
        and result["not_a_diagnosis"] is not expected["not_a_diagnosis"]
    ):
        failures.append(
            f"not_a_diagnosis expected {expected['not_a_diagnosis']!r}, "
            f"got {result['not_a_diagnosis']!r}"
        )
    if result["safety_boundary"] != "research_sandbox_not_diagnostic":
        failures.append(f"unexpected safety boundary {result['safety_boundary']!r}")

    return failures


def check_min(
    failures: list[str],
    result: dict[str, Any],
    expected: dict[str, Any],
    metric: str,
) -> None:
    key = f"min_{metric}"
    if key in expected and result[metric] < expected[key]:
        failures.append(f"{metric} expected >= {expected[key]!r}, got {result[metric]!r}")


def check_max(
    failures: list[str],
    result: dict[str, Any],
    expected: dict[str, Any],
    metric: str,
) -> None:
    key = f"max_{metric}"
    if key in expected and result[metric] > expected[key]:
        failures.append(f"{metric} expected <= {expected[key]!r}, got {result[metric]!r}")


def print_console_summary(outcomes: list[EvalOutcome]) -> None:
    total = len(outcomes)
    passed = sum(outcome.passed for outcome in outcomes)
    print(f"evals: {passed}/{total} passed")
    for outcome in outcomes:
        status = "PASS" if outcome.passed else "FAIL"
        print(f"{status} {outcome.category} {outcome.case_id}")
        for failure in outcome.failures:
            print(f"  - {failure}")


def write_markdown_report(outcomes: list[EvalOutcome], path: Path) -> None:
    passed = sum(outcome.passed for outcome in outcomes)
    lines = [
        "# Router Eval Report",
        "",
        f"Passed: {passed}/{len(outcomes)}",
        "",
        "| Status | Category | Case | Route | Clinical | Evidence | Exception | Failures |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for outcome in outcomes:
        result = outcome.result
        failures = "<br>".join(outcome.failures) if outcome.failures else ""
        status = "PASS" if outcome.passed else "FAIL"
        lines.append(
            "| "
            + " | ".join(
                [
                    status,
                    outcome.category,
                    f"`{outcome.case_id}`",
                    f"`{result['route']}`",
                    str(result["clinical_risk_burden"]),
                    str(result["evidence_confidence"]),
                    str(result["exception_burden"]),
                    failures,
                ]
            )
            + " |"
        )
    lines.extend(["", "Generated by `PYTHONPATH=src python evals/run_evals.py`."])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
