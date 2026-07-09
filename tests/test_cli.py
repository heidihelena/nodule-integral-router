import json

from nodule_integral.cli import main


def write_case(tmp_path, payload: object):
    path = tmp_path / "case.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def valid_case() -> dict[str, object]:
    return {
        "age": 54,
        "nodule_size_mm": 4,
        "nodule_type": "solid",
        "growth_status": "stable",
        "prior_imaging_available": True,
        "ct_quality": "adequate",
        "missing_fields": [],
    }


def test_cli_json_mode_outputs_route(tmp_path, capsys) -> None:
    path = write_case(tmp_path, valid_case())

    exit_code = main(["--json", str(path)])

    captured = capsys.readouterr()
    result = json.loads(captured.out)
    assert exit_code == 0
    assert result["route"] == "routine_follow_up"
    assert result["not_a_diagnosis"] is True


def test_cli_invalid_json_returns_nonzero(tmp_path, capsys) -> None:
    path = tmp_path / "bad.json"
    path.write_text("{not-json", encoding="utf-8")

    exit_code = main([str(path)])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "invalid JSON" in captured.err


def test_cli_validation_failure_returns_nonzero(tmp_path, capsys) -> None:
    path = write_case(tmp_path, {"age": 54})

    exit_code = main([str(path)])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "case validation failed" in captured.err
    assert "nodule_size_mm: is required" in captured.err


def test_cli_markdown_mode_keeps_safety_language(tmp_path, capsys) -> None:
    path = write_case(tmp_path, valid_case())

    exit_code = main(["--markdown", str(path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "not a diagnosis" in captured.out
    assert "malignancy probability" in captured.out
