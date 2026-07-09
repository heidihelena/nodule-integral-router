from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nodule_integral.rules import load_rule_file

from .schema import normalize_list, normalize_text


@dataclass(frozen=True)
class ValidationIssue:
    field: str
    message: str

    def format(self) -> str:
        return f"{self.field}: {self.message}"


class CaseValidationError(ValueError):
    def __init__(self, issues: list[ValidationIssue]) -> None:
        self.issues = issues
        super().__init__("; ".join(issue.format() for issue in issues))


def validate_case_payload(payload: Any, rules_dir: Path | None = None) -> None:
    if not isinstance(payload, dict):
        raise CaseValidationError([ValidationIssue("case", "expected a JSON object")])

    schema = load_rule_file("schema.yaml", rules_dir)
    issues: list[ValidationIssue] = []
    missing_fields = set(normalize_list(payload.get("missing_fields")))

    for field in schema.get("required_fields", []):
        if is_missing(payload.get(field)) and field not in missing_fields:
            issues.append(ValidationIssue(field, "is required"))

    validate_numeric_fields(payload, schema, issues)
    validate_categorical_fields(payload, schema, issues)
    validate_boolean_fields(payload, schema, issues)
    validate_conditional_required_fields(payload, schema, missing_fields, issues)
    validate_cross_field_ranges(payload, issues)

    if issues:
        raise CaseValidationError(issues)


def validate_numeric_fields(
    payload: dict[str, Any],
    schema: dict[str, Any],
    issues: list[ValidationIssue],
) -> None:
    for field, bounds in schema.get("numeric_fields", {}).items():
        value = payload.get(field)
        if is_missing(value):
            continue
        try:
            number = parse_number(value)
        except (TypeError, ValueError):
            issues.append(ValidationIssue(field, "must be numeric"))
            continue
        if field in schema.get("integer_fields", []) and not number.is_integer():
            issues.append(ValidationIssue(field, "must be an integer"))
        min_value = bounds.get("min")
        max_value = bounds.get("max")
        if min_value is not None and number < min_value:
            issues.append(ValidationIssue(field, f"must be >= {min_value}"))
        if max_value is not None and number > max_value:
            issues.append(ValidationIssue(field, f"must be <= {max_value}"))


def validate_categorical_fields(
    payload: dict[str, Any],
    schema: dict[str, Any],
    issues: list[ValidationIssue],
) -> None:
    categories = schema.get("categorical_fields", {})
    for field, allowed in categories.items():
        value = payload.get(field)
        if is_missing(value):
            continue
        if field == "morphology":
            values = normalize_list(value)
            invalid = [item for item in values if item not in allowed]
            if invalid:
                issues.append(
                    ValidationIssue(field, f"contains unsupported value(s): {', '.join(invalid)}")
                )
            continue
        normalized = normalize_text(value)
        if normalized not in allowed:
            issues.append(
                ValidationIssue(
                    field,
                    f"must be one of {', '.join(allowed)}",
                )
            )


def validate_boolean_fields(
    payload: dict[str, Any],
    schema: dict[str, Any],
    issues: list[ValidationIssue],
) -> None:
    for field in schema.get("boolean_fields", []):
        value = payload.get(field)
        if is_missing(value):
            continue
        if isinstance(value, bool):
            continue
        if isinstance(value, str) and value.strip().lower() in {
            "true",
            "false",
            "yes",
            "no",
            "1",
            "0",
        }:
            continue
        issues.append(ValidationIssue(field, "must be boolean"))


def validate_conditional_required_fields(
    payload: dict[str, Any],
    schema: dict[str, Any],
    missing_fields: set[str],
    issues: list[ValidationIssue],
) -> None:
    for rule in schema.get("conditional_required_fields", []):
        when = rule["when"]
        when_value = normalize_text(payload.get(when["field"]))
        field = rule["field"]
        if (
            when_value == when["equals"]
            and is_missing(payload.get(field))
            and field not in missing_fields
        ):
            issues.append(ValidationIssue(field, rule.get("rationale", "is required")))


def validate_cross_field_ranges(payload: dict[str, Any], issues: list[ValidationIssue]) -> None:
    solid_component = payload.get("solid_component_mm")
    nodule_size = payload.get("nodule_size_mm")
    if is_missing(solid_component) or is_missing(nodule_size):
        return
    try:
        solid_component_value = parse_number(solid_component)
        nodule_size_value = parse_number(nodule_size)
    except (TypeError, ValueError):
        return
    if solid_component_value > nodule_size_value:
        issues.append(
            ValidationIssue(
                "solid_component_mm",
                "must be <= nodule_size_mm",
            )
        )


def is_missing(value: Any) -> bool:
    return value in (None, "", [])


def parse_number(value: Any) -> float:
    if value is None or isinstance(value, bool):
        raise ValueError
    return float(value)
