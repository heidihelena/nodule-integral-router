from nodule_integral.schema import NoduleCase
from nodule_integral.scoring import score_case
from nodule_integral.triggers import evaluate_triggers


def test_scoring_uses_three_axes() -> None:
    case = NoduleCase.from_dict(
        {
            "age": 67,
            "smoking_status": "former",
            "pack_years": 35,
            "nodule_size_mm": 8,
            "nodule_type": "part_solid",
            "solid_component_mm": 4,
            "location": "right_upper_lobe",
            "growth_status": "new",
            "prior_imaging_available": True,
            "ct_quality": "adequate",
            "morphology": ["part_solid"],
        }
    )
    triggers = evaluate_triggers(case)
    scores = score_case(case, triggers)

    assert scores.clinical_risk_burden == 7
    assert scores.evidence_confidence == 1.0
    assert scores.exception_burden == 0


def test_missing_prior_imaging_lowers_evidence_and_adds_exception() -> None:
    case = NoduleCase.from_dict(
        {
            "age": 61,
            "nodule_size_mm": 5,
            "nodule_type": "solid",
            "growth_status": "unknown",
            "prior_imaging_available": False,
            "ct_quality": "adequate",
            "morphology": ["solid"],
        }
    )
    triggers = evaluate_triggers(case)
    scores = score_case(case, triggers)

    assert scores.evidence_confidence == 0.74
    assert scores.exception_burden == 2
