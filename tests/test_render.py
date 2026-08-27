from __future__ import annotations

import csv
import io
import json
from dataclasses import replace

from editionbridge.mapping import map_plan
from editionbridge.model import Anchor, Assignment, Edition, Plan, Work
from editionbridge.render import render_crosswalk


def crosswalk():  # type: ignore[no-untyped-def]
    plan = Plan(
        work=Work("The Lantern <House>", "en"),
        source_edition="paperback",
        editions=(
            Edition("paperback", "Paperback", 1, 200),
            Edition("hardcover", "Hardcover", 7, 250),
        ),
        anchors=(
            Anchor("chapter-2", "Chapter 2", {"paperback": 40, "hardcover": 55}),
            Anchor("chapter-3", "Chapter 3", {"paperback": 90, "hardcover": 116}),
        ),
        assignments=(Assignment("week-1", "Week | 1", 20, 69),),
    )
    return map_plan(plan)


def test_renders_four_deterministic_artifacts() -> None:
    first = render_crosswalk(crosswalk())
    second = render_crosswalk(crosswalk())

    assert first == second
    assert list(first) == [
        "reading-plan.md",
        "reading-plan.csv",
        "reading-plan.json",
        "reading-plan.html",
    ]


def test_json_preserves_machine_readable_boundary_evidence() -> None:
    document = json.loads(render_crosswalk(crosswalk())["reading-plan.json"])

    hardcover = document["assignments"][0]["editions"][1]
    assert hardcover["pages"] == {"start": 30, "end": 91}
    assert hardcover["status"] == "interpolated"
    assert hardcover["boundaries"]["start"] == {
        "status": "interpolated",
        "value": "395/13",
        "anchors": ["content-start", "chapter-2"],
    }
    assert document["mapping"]["rounding"] == "outward"


def test_csv_contains_one_row_per_assignment_and_edition() -> None:
    rendered = render_crosswalk(crosswalk())["reading-plan.csv"]
    rows = list(csv.DictReader(io.StringIO(rendered)))

    assert len(rows) == 2
    assert rows[1]["edition_id"] == "hardcover"
    assert rows[1]["pages"] == "30-91"
    assert rows[1]["start_basis"] == "content-start -> chapter-2"


def test_human_outputs_escape_user_text_and_disclose_estimates() -> None:
    artifacts = render_crosswalk(crosswalk())

    assert "Week \\| 1" in artifacts["reading-plan.md"]
    assert "The Lantern &lt;House&gt;" in artifacts["reading-plan.md"]
    assert "The Lantern <House>" not in artifacts["reading-plan.md"]
    assert "interpolated estimate" in artifacts["reading-plan.md"]
    assert "The Lantern &lt;House&gt;" in artifacts["reading-plan.html"]
    assert "<House>" not in artifacts["reading-plan.html"]


def test_csv_neutralizes_spreadsheet_formula_text() -> None:
    original = crosswalk().plan
    unsafe_assignment = replace(original.assignments[0], label="=1+1")
    plan = replace(original, assignments=(unsafe_assignment,))

    rows = list(csv.DictReader(io.StringIO(render_crosswalk(map_plan(plan))["reading-plan.csv"])))

    assert rows[0]["assignment_label"] == "'=1+1"
