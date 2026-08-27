from __future__ import annotations

from fractions import Fraction

import pytest

from editionbridge.mapping import map_plan
from editionbridge.model import Anchor, Assignment, Edition, InputError, Plan, Work


def plan_with(
    assignments: tuple[Assignment, ...],
    *,
    target: Edition | None = None,
    target_anchor_pages: tuple[int, int] = (55, 116),
) -> Plan:
    target = target or Edition("hardcover", "Hardcover", 7, 250)
    return Plan(
        work=Work("The Lantern House", "en"),
        source_edition="paperback",
        editions=(
            Edition("paperback", "Paperback", 1, 200),
            target,
        ),
        anchors=(
            Anchor(
                "chapter-2",
                "Chapter 2",
                {"paperback": 40, target.id: target_anchor_pages[0]},
            ),
            Anchor(
                "chapter-3",
                "Chapter 3",
                {"paperback": 90, target.id: target_anchor_pages[1]},
            ),
        ),
        assignments=assignments,
    )


def one_assignment(start_page: int, end_page: int) -> tuple[Assignment, ...]:
    return (Assignment("week-1", "Week 1", start_page, end_page),)


def test_maps_an_anchor_bounded_range_exactly() -> None:
    result = map_plan(plan_with(one_assignment(1, 39)))

    source, target = result.assignments[0].ranges
    assert (source.start_page, source.end_page, source.status) == (1, 39, "exact")
    assert (target.start_page, target.end_page, target.status) == (7, 54, "exact")
    assert target.start_boundary.value == Fraction(7)
    assert target.start_boundary.anchor_ids == ("content-start",)
    assert target.end_boundary.value == Fraction(55)
    assert target.end_boundary.anchor_ids == ("chapter-2",)


def test_interpolates_with_fractions_and_rounds_outward() -> None:
    result = map_plan(plan_with(one_assignment(20, 69)))

    target = result.assignments[0].ranges[1]
    assert target.start_boundary.value == Fraction(395, 13)
    assert target.end_boundary.value == Fraction(458, 5)
    assert target.start_boundary.anchor_ids == ("content-start", "chapter-2")
    assert target.end_boundary.anchor_ids == ("chapter-2", "chapter-3")
    assert (target.start_page, target.end_page, target.status) == (30, 91, "interpolated")


def test_maps_the_final_inclusive_page_to_the_content_end_boundary() -> None:
    result = map_plan(plan_with(one_assignment(90, 200)))

    target = result.assignments[0].ranges[1]
    assert (target.start_page, target.end_page, target.status) == (116, 250, "exact")
    assert target.end_boundary.value == Fraction(251)
    assert target.end_boundary.anchor_ids == ("content-end",)


def test_compressed_segment_still_keeps_the_estimated_target_page() -> None:
    compressed = Edition("compact", "Compact", 10, 25)
    result = map_plan(
        plan_with(
            one_assignment(41, 41),
            target=compressed,
            target_anchor_pages=(15, 20),
        )
    )

    target = result.assignments[0].ranges[1]
    assert target.start_boundary.value == Fraction(151, 10)
    assert target.end_boundary.value == Fraction(76, 5)
    assert (target.start_page, target.end_page) == (15, 15)


def test_preserves_declared_edition_order_for_every_assignment() -> None:
    result = map_plan(
        plan_with(
            (
                Assignment("week-1", "Week 1", 1, 39),
                Assignment("week-2", "Week 2", 40, 89),
            )
        )
    )

    assert [item.assignment.id for item in result.assignments] == ["week-1", "week-2"]
    assert [
        [page_range.edition.id for page_range in item.ranges] for item in result.assignments
    ] == [
        ["paperback", "hardcover"],
        ["paperback", "hardcover"],
    ]


def test_rejects_a_first_page_anchor_that_does_not_align_with_content_start() -> None:
    plan = plan_with(one_assignment(1, 39), target_anchor_pages=(55, 116))
    misaligned = Plan(
        work=plan.work,
        source_edition=plan.source_edition,
        editions=plan.editions,
        anchors=(
            Anchor("chapter-1", "Chapter 1", {"paperback": 1, "hardcover": 12}),
            plan.anchors[1],
        ),
        assignments=plan.assignments,
    )

    with pytest.raises(InputError, match=r"Anchor 'chapter-1'.*content start.*Fix:"):
        map_plan(misaligned)
