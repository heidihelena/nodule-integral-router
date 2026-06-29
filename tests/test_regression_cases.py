import json
from pathlib import Path

from nodule_integral.report import evaluate_case

ROOT = Path(__file__).resolve().parents[1]


def load_example(name: str) -> dict:
    with (ROOT / "examples" / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def test_low_risk_solid_routes_to_routine_follow_up() -> None:
    result = evaluate_case(load_example("low_risk_solid.json"))

    assert result["route"] == "routine_follow_up"
    assert result["not_a_diagnosis"] is True


def test_part_solid_new_nodule_routes_to_specialist_review() -> None:
    result = evaluate_case(load_example("part_solid_growth.json"))

    assert result["route"] == "specialist_review"
    assert "part_solid_trigger" in result["active_triggers"]
    assert "growth_trigger" in result["active_triggers"]


def test_missing_prior_ct_routes_to_manual_review() -> None:
    result = evaluate_case(load_example("missing_prior_ct.json"))

    assert result["route"] == "manual_review"
    assert "missing_prior_imaging" in result["audit_flags"]


def test_prior_cancer_exception_routes_to_specialist_review() -> None:
    result = evaluate_case(load_example("prior_cancer_exception.json"))

    assert result["route"] == "specialist_review"
    assert "prior_cancer_trigger" in result["active_triggers"]


def test_discordant_report_routes_to_blocked_review() -> None:
    result = evaluate_case(load_example("discordant_report.json"))

    assert result["route"] == "blocked_review"
    assert "discordant_report_trigger" in result["active_triggers"]
