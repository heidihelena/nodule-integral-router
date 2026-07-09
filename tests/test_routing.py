from nodule_integral.report import evaluate_case
from nodule_integral.rules import load_rule_file

ALLOWED_ROUTES = {"routine_follow_up", "manual_review", "specialist_review", "blocked_review"}


def test_routing_rules_only_define_allowed_route_labels() -> None:
    rules = load_rule_file("routing.yaml")

    assert set(rules["routes"]) == ALLOWED_ROUTES


def test_missing_core_fields_block_review() -> None:
    result = evaluate_case(
        {
            "age": 61,
            "nodule_size_mm": 5,
            "growth_status": "unknown",
            "prior_imaging_available": True,
            "ct_quality": "adequate",
            "missing_fields": ["nodule_type"],
        }
    )

    assert result["route"] == "blocked_review"
    assert result["evidence_confidence"] < 0.5


def test_discordant_report_blocks_review() -> None:
    result = evaluate_case(
        {
            "age": 62,
            "nodule_size_mm": 7,
            "nodule_type": "solid",
            "growth_status": "stable",
            "prior_imaging_available": True,
            "ct_quality": "adequate",
            "discordant_report": True,
        }
    )

    assert result["route"] == "blocked_review"
    assert "discordant_report" in result["audit_flags"]
