from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from editionbridge.model import InputError, load_plan


def valid_data() -> dict[str, Any]:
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
        "assignments": [{"id": "week-1", "label": "Week 1", "start_page": 1, "end_page": 39}],
    }


def write_json(tmp_path: Path, data: dict[str, Any]) -> Path:
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_loads_a_valid_plan(tmp_path: Path) -> None:
    plan = load_plan(write_json(tmp_path, valid_data()))

    assert plan.work.title == "The Lantern House"
    assert plan.source_edition == "paperback"
    assert [edition.id for edition in plan.editions] == ["paperback", "hardcover"]
    assert plan.anchors[0].pages["hardcover"] == 55
    assert plan.assignments[0].end_page == 39


def test_rejects_duplicate_json_keys(tmp_path: Path) -> None:
    path = tmp_path / "duplicate.json"
    path.write_text('{"schema_version": 1, "schema_version": 1}', encoding="utf-8")

    with pytest.raises(InputError, match=r"Duplicate JSON key 'schema_version'.*Fix:"):
        load_plan(path)


def test_rejects_unknown_top_level_key(tmp_path: Path) -> None:
    data = valid_data()
    data["surprise"] = True

    with pytest.raises(InputError, match=r"Unknown field 'surprise' in plan.*Fix:"):
        load_plan(write_json(tmp_path, data))


def test_rejects_boolean_page_number(tmp_path: Path) -> None:
    data = valid_data()
    data["editions"][0]["first_page"] = True

    with pytest.raises(InputError, match=r"first_page must be an integer.*Fix:"):
        load_plan(write_json(tmp_path, data))


def test_rejects_unknown_source_edition(tmp_path: Path) -> None:
    data = valid_data()
    data["source_edition"] = "missing"

    with pytest.raises(InputError, match=r"source_edition 'missing' is not declared.*Fix:"):
        load_plan(write_json(tmp_path, data))


def test_rejects_reordered_anchor_pages(tmp_path: Path) -> None:
    data = valid_data()
    data["anchors"][1]["pages"]["hardcover"] = 54

    with pytest.raises(
        InputError,
        match=r"Anchor 'chapter-3' is not strictly increasing in edition 'hardcover'.*Fix:",
    ):
        load_plan(write_json(tmp_path, data))


def test_rejects_assignment_outside_source_content(tmp_path: Path) -> None:
    data = valid_data()
    data["assignments"][0]["end_page"] = 201

    with pytest.raises(
        InputError,
        match=r"Assignment 'week-1' is outside the declared content pages.*Fix:",
    ):
        load_plan(write_json(tmp_path, data))


def test_rejects_terminal_control_characters_in_text(tmp_path: Path) -> None:
    data = valid_data()
    data["work"]["title"] = "Safe title\u001b[31m"

    with pytest.raises(InputError, match=r"work.title contains a control character.*Fix:"):
        load_plan(write_json(tmp_path, data))
