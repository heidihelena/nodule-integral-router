from __future__ import annotations

from pathlib import Path
from typing import Any

from nodule_integral.routing import route_case
from nodule_integral.schema import SAFETY_BOUNDARY, NoduleCase
from nodule_integral.scoring import score_case
from nodule_integral.triggers import evaluate_triggers
from nodule_integral.validation import validate_case_payload

MODEL_VERSION = "0.1.0"


def evaluate_case(payload: dict[str, Any], rules_dir: Path | None = None) -> dict[str, Any]:
    validate_case_payload(payload, rules_dir)
    case = NoduleCase.from_dict(payload)
    triggers = evaluate_triggers(case, rules_dir)
    scores = score_case(case, triggers, rules_dir)
    route = route_case(case, triggers, scores, rules_dir)
    context = case.to_context()

    trigger_rationales = [trigger.rationale for trigger in triggers]
    score_rationales = [item.rationale for item in scores.clinical_contributions]
    audit_flags = build_audit_flags(context, triggers, scores.evidence_confidence)

    return {
        "model_version": MODEL_VERSION,
        "active_triggers": [trigger.name for trigger in triggers],
        "clinical_risk_burden": scores.clinical_risk_burden,
        "evidence_confidence": scores.evidence_confidence,
        "exception_burden": scores.exception_burden,
        "route": route.route,
        "audit_flags": audit_flags,
        "rationale": _dedupe(trigger_rationales + score_rationales + [route.rationale]),
        "missing_core_fields": context["missing_core_field_names"],
        "score_details": {
            "clinical_risk_burden": [item.__dict__ for item in scores.clinical_contributions],
            "evidence_confidence": [item.__dict__ for item in scores.evidence_contributions],
            "exception_burden": [item.__dict__ for item in scores.exception_contributions],
        },
        "safety_boundary": SAFETY_BOUNDARY,
        "not_a_diagnosis": True,
    }


def build_audit_flags(
    context: dict[str, Any],
    triggers: list[Any],
    evidence_confidence: float,
) -> list[str]:
    flags: list[str] = []
    trigger_names = {trigger.name for trigger in triggers}
    if context["missing_core_fields"]:
        fields = ",".join(context["missing_core_field_names"])
        flags.append(f"missing_core_fields:{fields}")
    if evidence_confidence < 0.5:
        flags.append("evidence_confidence_below_block_threshold")
    if context["growth_status_unknown"]:
        flags.append("unknown_growth_status")
    if context["part_solid_missing_solid_component"]:
        flags.append("missing_solid_component_mm")
    if context["multiple_nodules"]:
        flags.append("multiple_nodules")
    if "missing_prior_imaging_trigger" in trigger_names:
        flags.append("missing_prior_imaging")
    if "poor_image_quality_trigger" in trigger_names:
        flags.append("poor_image_quality")
    if "discordant_report_trigger" in trigger_names:
        flags.append("discordant_report")
    return flags


def format_markdown_report(result: dict[str, Any]) -> str:
    trigger_text = ", ".join(result["active_triggers"]) or "none"
    flag_text = ", ".join(result["audit_flags"]) or "none"
    rationale = "\n".join(f"- {item}" for item in result["rationale"])
    return f"""# Nodule Integral Router Report

Route: `{result["route"]}`

Active triggers: {trigger_text}

Clinical risk burden: {result["clinical_risk_burden"]}
Evidence confidence: {result["evidence_confidence"]}
Exception burden: {result["exception_burden"]}

Audit flags: {flag_text}

## Rationale

{rationale}

Safety boundary: `{result["safety_boundary"]}`

This is not a diagnosis, malignancy probability, guideline decision, or treatment instruction.
"""


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out
