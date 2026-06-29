from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

CORE_FIELDS = (
    "age",
    "nodule_size_mm",
    "nodule_type",
    "growth_status",
    "prior_imaging_available",
    "ct_quality",
)

SAFETY_BOUNDARY = "research_sandbox_not_diagnostic"

TEXT_ALIASES = {
    "part-solid": "part_solid",
    "part solid": "part_solid",
    "subsolid": "subsolid",
    "non-solid": "non_solid",
    "non solid": "non_solid",
    "ground-glass": "ground_glass",
    "ground glass": "ground_glass",
    "right upper lobe": "right_upper_lobe",
    "left upper lobe": "left_upper_lobe",
    "right lower lobe": "right_lower_lobe",
    "left lower lobe": "left_lower_lobe",
}


def normalize_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip().lower().replace("/", "_")
    text = "_".join(text.replace("-", " ").split())
    return TEXT_ALIASES.get(text, text)


def normalize_list(values: Any) -> list[str]:
    if values is None:
        return []
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list):
        values = list(values)
    return [item for item in (normalize_text(value) for value in values) if item]


def as_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y"}
    return bool(value)


def as_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    return float(value)


@dataclass(frozen=True)
class NoduleCase:
    age: int | None = None
    sex: str | None = None
    smoking_status: str | None = None
    pack_years: float | None = None
    prior_cancer: bool = False
    immunosuppression: bool = False
    nodule_size_mm: float | None = None
    nodule_type: str | None = None
    solid_component_mm: float | None = None
    nodule_count: int | None = None
    location: str | None = None
    growth_status: str | None = None
    prior_imaging_available: bool | None = None
    ct_quality: str | None = None
    morphology: list[str] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    discordant_report: bool = False
    thin_slice_ct_available: bool | None = None

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> NoduleCase:
        missing_fields = normalize_list(payload.get("missing_fields"))
        morphology = normalize_list(payload.get("morphology"))
        nodule_type = normalize_text(payload.get("nodule_type"))
        if nodule_type and nodule_type not in morphology:
            morphology.append(nodule_type)

        return cls(
            age=int(payload["age"]) if payload.get("age") not in (None, "") else None,
            sex=normalize_text(payload.get("sex")),
            smoking_status=normalize_text(payload.get("smoking_status")),
            pack_years=as_float(payload.get("pack_years")),
            prior_cancer=as_bool(payload.get("prior_cancer")),
            immunosuppression=as_bool(payload.get("immunosuppression")),
            nodule_size_mm=as_float(payload.get("nodule_size_mm")),
            nodule_type=nodule_type,
            solid_component_mm=as_float(payload.get("solid_component_mm")),
            nodule_count=(
                int(payload["nodule_count"])
                if payload.get("nodule_count") not in (None, "")
                else None
            ),
            location=normalize_text(payload.get("location")),
            growth_status=normalize_text(payload.get("growth_status")),
            prior_imaging_available=(
                None
                if payload.get("prior_imaging_available") is None
                else as_bool(payload.get("prior_imaging_available"))
            ),
            ct_quality=normalize_text(payload.get("ct_quality")),
            morphology=morphology,
            missing_fields=missing_fields,
            discordant_report=as_bool(payload.get("discordant_report")),
            thin_slice_ct_available=(
                None
                if payload.get("thin_slice_ct_available") is None
                else as_bool(payload.get("thin_slice_ct_available"))
            ),
        )

    def to_context(self) -> dict[str, Any]:
        data = {
            "age": self.age,
            "sex": self.sex,
            "smoking_status": self.smoking_status,
            "pack_years": self.pack_years,
            "prior_cancer": self.prior_cancer,
            "immunosuppression": self.immunosuppression,
            "nodule_size_mm": self.nodule_size_mm,
            "nodule_type": self.nodule_type,
            "solid_component_mm": self.solid_component_mm,
            "nodule_count": self.nodule_count,
            "location": self.location,
            "growth_status": self.growth_status,
            "prior_imaging_available": self.prior_imaging_available,
            "ct_quality": self.ct_quality,
            "morphology": self.morphology,
            "missing_fields": self.missing_fields,
            "discordant_report": self.discordant_report,
            "thin_slice_ct_available": self.thin_slice_ct_available,
        }
        missing_core = self.missing_core_fields()
        data["missing_core_fields"] = bool(missing_core)
        data["missing_core_field_names"] = missing_core
        data["morphology_reported"] = bool(self.morphology or self.nodule_type)
        data["nodule_size_reported"] = self.nodule_size_mm is not None
        data["no_report_contradiction"] = not self.discordant_report
        data["adequate_or_better_ct"] = self.ct_quality in {"adequate", "good", "thin_slice"}
        data["part_solid_missing_solid_component"] = (
            self.is_part_solid() and self.solid_component_mm is None
        )
        data["growth_status_unknown"] = self.growth_status in {"unknown", "unavailable", "unclear"}
        data["multiple_nodules"] = self.nodule_count is not None and self.nodule_count > 1
        return data

    def missing_core_fields(self) -> list[str]:
        context = {
            "age": self.age,
            "nodule_size_mm": self.nodule_size_mm,
            "nodule_type": self.nodule_type,
            "growth_status": self.growth_status,
            "prior_imaging_available": self.prior_imaging_available,
            "ct_quality": self.ct_quality,
        }
        missing = [field_name for field_name, value in context.items() if value in (None, "", [])]
        if self.is_part_solid() and self.solid_component_mm is None:
            missing.append("solid_component_mm")
        for field_name in self.missing_fields:
            if field_name in CORE_FIELDS and field_name not in missing:
                missing.append(field_name)
            if (
                field_name == "solid_component_mm"
                and self.is_part_solid()
                and field_name not in missing
            ):
                missing.append(field_name)
        return missing

    def is_part_solid(self) -> bool:
        return self.nodule_type == "part_solid" or "part_solid" in self.morphology
