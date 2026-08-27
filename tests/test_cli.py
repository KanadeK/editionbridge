from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from editionbridge.cli import main


def plan_data() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "work": {"title": "The Lantern House", "language": "en"},
        "source_edition": "paperback",
        "editions": [
            {"id": "paperback", "label": "Paperback", "first_page": 1, "last_page": 200},
            {"id": "hardcover", "label": "Hardcover", "first_page": 7, "last_page": 250},
        ],
        "anchors": [
            {
                "id": "chapter-2",
                "label": "Chapter 2",
                "pages": {"paperback": 40, "hardcover": 55},
            },
            {
                "id": "chapter-3",
                "label": "Chapter 3",
                "pages": {"paperback": 90, "hardcover": 116},
            },
        ],
        "assignments": [{"id": "week-1", "label": "Week 1", "start_page": 20, "end_page": 69}],
    }


def write_plan(tmp_path: Path, data: object | None = None) -> Path:
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan_data() if data is None else data), encoding="utf-8")
    return path


def test_validate_prints_a_concise_summary(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    exit_code = main(["validate", str(write_plan(tmp_path))])

    assert exit_code == 0
    assert capsys.readouterr().out == (
        "Valid: The Lantern House — 2 editions, 2 anchors, 1 assignment.\n"
    )


def test_compile_writes_all_artifacts_after_success(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    output = tmp_path / "result"
    exit_code = main(["compile", str(write_plan(tmp_path)), "--out", str(output)])

    assert exit_code == 0
    assert sorted(path.name for path in output.iterdir()) == [
        "reading-plan.csv",
        "reading-plan.html",
        "reading-plan.json",
        "reading-plan.md",
    ]
    assert "Created 4 files" in capsys.readouterr().out
    document = json.loads((output / "reading-plan.json").read_text(encoding="utf-8"))
    assert document["assignments"][0]["editions"][1]["pages"] == {"start": 30, "end": 91}


def test_invalid_input_returns_two_and_creates_no_output(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    output = tmp_path / "result"
    path = write_plan(tmp_path, {"schema_version": 1})

    assert main(["compile", str(path), "--out", str(output)]) == 2
    assert "Fix:" in capsys.readouterr().err
    assert not output.exists()


def test_existing_output_is_not_modified(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    output = tmp_path / "result"
    output.mkdir()
    marker = output / "keep.txt"
    marker.write_text("keep", encoding="utf-8")

    assert main(["compile", str(write_plan(tmp_path)), "--out", str(output)]) == 2
    assert "Output directory already exists" in capsys.readouterr().err
    assert marker.read_text(encoding="utf-8") == "keep"
