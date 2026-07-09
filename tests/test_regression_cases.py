import json
from pathlib import Path
from typing import Any

from nodule_integral.report import evaluate_case

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_ROUTES = {"routine_follow_up", "manual_review", "specialist_review", "blocked_review"}


def load_example(name: str) -> dict:
    with (ROOT / "examples" / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_expected_routes() -> dict[str, dict[str, Any]]:
    with (ROOT / "examples" / "expected_routes.json").open("r", encoding="utf-8") as handle:
        loaded = json.load(handle)
    return loaded


def test_examples_match_expected_routes_and_flags() -> None:
    expected_routes = load_expected_routes()

    for filename, expected in expected_routes.items():
        result = evaluate_case(load_example(filename))

        assert result["route"] == expected["route"], filename
        assert result["route"] in ALLOWED_ROUTES, filename
        assert result["audit_flags"] == expected["audit_flags"], filename
        assert result["safety_boundary"] == "research_sandbox_not_diagnostic", filename
        assert result["not_a_diagnosis"] is True, filename


def test_output_audit_fields_are_present() -> None:
    result = evaluate_case(load_example("part_solid_growth.json"))

    assert result["ruleset_fingerprint"]["algorithm"] == "sha256"
    assert len(result["ruleset_fingerprint"]["value"]) == 64
    assert result["trigger_details"]
    assert all(item["name"] and item["reason"] for item in result["trigger_details"])
    assert result["route_details"]["matched_rule"] == "specialist_review"
    assert result["route_details"]["deciding_conditions"]
    assert result["route_details"]["deciding_thresholds"]
    assert result["route_details"]["route_thresholds"]


def test_default_rules_output_is_deterministic() -> None:
    payload = load_example("part_solid_growth.json")

    first = evaluate_case(payload)
    second = evaluate_case(payload)

    assert first == second


def test_allowed_route_labels_are_stable() -> None:
    expected_routes = load_expected_routes()
    observed = {evaluate_case(load_example(filename))["route"] for filename in expected_routes}

    assert observed <= ALLOWED_ROUTES
    assert set(expected_routes[name]["route"] for name in expected_routes) <= ALLOWED_ROUTES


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
