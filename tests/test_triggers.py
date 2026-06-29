from nodule_integral.schema import NoduleCase
from nodule_integral.triggers import evaluate_triggers


def test_part_solid_growth_triggers_are_active() -> None:
    case = NoduleCase.from_dict(
        {
            "age": 67,
            "smoking_status": "former",
            "pack_years": 35,
            "nodule_size_mm": 8,
            "nodule_type": "part-solid",
            "location": "right upper lobe",
            "growth_status": "new",
            "prior_imaging_available": True,
            "ct_quality": "adequate",
        }
    )

    names = {trigger.name for trigger in evaluate_triggers(case)}

    assert "part_solid_trigger" in names
    assert "growth_trigger" in names
    assert "smoking_trigger" in names
    assert "upper_lobe_trigger" in names


def test_trigger_does_not_equal_diagnosis() -> None:
    case = NoduleCase.from_dict(
        {
            "age": 67,
            "nodule_size_mm": 8,
            "nodule_type": "part_solid",
            "growth_status": "new",
            "prior_imaging_available": True,
            "ct_quality": "adequate",
        }
    )

    trigger_names = [trigger.name for trigger in evaluate_triggers(case)]

    assert trigger_names
    assert "malignancy" not in " ".join(trigger_names)


def test_minimal_former_smoking_does_not_activate_smoking_trigger() -> None:
    case = NoduleCase.from_dict(
        {
            "age": 55,
            "smoking_status": "former",
            "pack_years": 1,
            "nodule_size_mm": 6,
            "nodule_type": "solid",
            "growth_status": "stable",
            "prior_imaging_available": True,
            "ct_quality": "adequate",
        }
    )

    names = {trigger.name for trigger in evaluate_triggers(case)}

    assert "smoking_trigger" not in names


def test_multiple_nodules_trigger_is_active() -> None:
    case = NoduleCase.from_dict(
        {
            "age": 60,
            "nodule_size_mm": 4,
            "nodule_type": "solid",
            "nodule_count": 3,
            "growth_status": "stable",
            "prior_imaging_available": True,
            "ct_quality": "adequate",
        }
    )

    names = {trigger.name for trigger in evaluate_triggers(case)}

    assert "multiple_nodules_trigger" in names
