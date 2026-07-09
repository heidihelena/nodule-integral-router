import pytest

from nodule_integral.report import evaluate_case
from nodule_integral.validation import CaseValidationError, validate_case_payload


def valid_case(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "age": 54,
        "sex": "female",
        "smoking_status": "never",
        "pack_years": 0,
        "prior_cancer": False,
        "immunosuppression": False,
        "nodule_size_mm": 4,
        "nodule_type": "solid",
        "location": "right_lower_lobe",
        "growth_status": "stable",
        "prior_imaging_available": True,
        "ct_quality": "adequate",
        "morphology": ["solid"],
        "missing_fields": [],
    }
    payload.update(overrides)
    return payload


def test_non_object_input_is_rejected() -> None:
    with pytest.raises(CaseValidationError, match="expected a JSON object"):
        validate_case_payload([])


def test_missing_required_field_is_rejected_when_not_declared_missing() -> None:
    payload = valid_case()
    payload.pop("nodule_type")

    with pytest.raises(CaseValidationError) as exc_info:
        evaluate_case(payload)

    assert "nodule_type: is required" in str(exc_info.value)


def test_declared_missing_core_field_routes_to_blocked_review() -> None:
    payload = valid_case(missing_fields=["nodule_type"])
    payload.pop("nodule_type")

    result = evaluate_case(payload)

    assert result["route"] == "blocked_review"
    assert "missing_core_fields:nodule_type" in result["audit_flags"]


def test_invalid_categorical_value_is_rejected() -> None:
    with pytest.raises(CaseValidationError) as exc_info:
        evaluate_case(valid_case(nodule_type="calcified_planet"))

    assert "nodule_type: must be one of" in str(exc_info.value)


def test_numeric_ranges_are_enforced() -> None:
    with pytest.raises(CaseValidationError) as exc_info:
        evaluate_case(valid_case(age=-1, nodule_size_mm=51, pack_years=201))

    message = str(exc_info.value)
    assert "age: must be >= 0" in message
    assert "nodule_size_mm: must be <= 50" in message
    assert "pack_years: must be <= 200" in message


def test_integer_fields_reject_fractional_values() -> None:
    with pytest.raises(CaseValidationError) as exc_info:
        evaluate_case(valid_case(age=54.5))

    assert "age: must be an integer" in str(exc_info.value)


def test_solid_component_cannot_exceed_nodule_size() -> None:
    with pytest.raises(CaseValidationError) as exc_info:
        evaluate_case(
            valid_case(
                nodule_size_mm=8,
                nodule_type="part_solid",
                morphology=["part_solid"],
                solid_component_mm=9,
            )
        )

    assert "solid_component_mm: must be <= nodule_size_mm" in str(exc_info.value)


def test_part_solid_requires_solid_component_when_not_declared_missing() -> None:
    with pytest.raises(CaseValidationError) as exc_info:
        evaluate_case(valid_case(nodule_type="part_solid", morphology=["part_solid"]))

    assert "solid_component_mm" in str(exc_info.value)


@pytest.mark.parametrize(
    "payload",
    [
        valid_case(age=0, nodule_size_mm=0, pack_years=0),
        valid_case(age=120, nodule_size_mm=50, pack_years=200),
        valid_case(
            age=120,
            nodule_size_mm=50,
            nodule_type="part_solid",
            morphology=["part_solid"],
            solid_component_mm=50,
            pack_years=200,
        ),
    ],
)
def test_borderline_numeric_values_are_accepted(payload: dict[str, object]) -> None:
    validate_case_payload(payload)
