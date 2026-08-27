"""Piecewise page-range mapping with exact rational arithmetic."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from typing import Literal

from editionbridge.model import Assignment, Edition, InputError, Plan

BoundaryStatus = Literal["exact", "interpolated"]


@dataclass(frozen=True)
class BoundaryResult:
    value: Fraction
    status: BoundaryStatus
    anchor_ids: tuple[str, ...]


@dataclass(frozen=True)
class PageRange:
    edition: Edition
    start_page: int
    end_page: int
    status: BoundaryStatus
    start_boundary: BoundaryResult
    end_boundary: BoundaryResult


@dataclass(frozen=True)
class MappedAssignment:
    assignment: Assignment
    ranges: tuple[PageRange, ...]


@dataclass(frozen=True)
class Crosswalk:
    plan: Plan
    assignments: tuple[MappedAssignment, ...]


@dataclass(frozen=True)
class _Boundary:
    anchor_id: str
    source_page: int
    target_page: int


def _boundaries(plan: Plan, target: Edition) -> tuple[_Boundary, ...]:
    source = plan.edition(plan.source_edition)
    boundaries = [_Boundary("content-start", source.first_page, target.first_page)]
    for anchor in plan.anchors:
        source_page = anchor.pages[source.id]
        target_page = anchor.pages[target.id]
        starts_source = source_page == source.first_page
        starts_target = target_page == target.first_page
        if starts_source != starts_target:
            raise InputError(
                f"Anchor '{anchor.id}' does not align with the content start in every edition. "
                "Fix: move the anchor after each first_page, or set it to first_page "
                "in every edition."
            )
        if starts_source:
            boundaries[0] = _Boundary(anchor.id, source_page, target_page)
        else:
            boundaries.append(_Boundary(anchor.id, source_page, target_page))
    boundaries.append(_Boundary("content-end", source.last_page + 1, target.last_page + 1))
    return tuple(boundaries)


def _map_boundary(source_page: int, boundaries: tuple[_Boundary, ...]) -> BoundaryResult:
    for boundary in boundaries:
        if source_page == boundary.source_page:
            return BoundaryResult(
                value=Fraction(boundary.target_page),
                status="exact",
                anchor_ids=(boundary.anchor_id,),
            )
    for left, right in pairwise(boundaries):
        if left.source_page < source_page < right.source_page:
            source_offset = Fraction(source_page - left.source_page)
            source_span = right.source_page - left.source_page
            target_span = right.target_page - left.target_page
            mapped = Fraction(left.target_page) + source_offset * target_span / source_span
            return BoundaryResult(
                value=mapped,
                status="interpolated",
                anchor_ids=(left.anchor_id, right.anchor_id),
            )
    raise AssertionError("validated assignment boundary is outside the content bounds")


def _floor(value: Fraction) -> int:
    return value.numerator // value.denominator


def _ceil(value: Fraction) -> int:
    return -(-value.numerator // value.denominator)


def _source_range(assignment: Assignment, edition: Edition) -> PageRange:
    start = BoundaryResult(Fraction(assignment.start_page), "exact", ("source-input",))
    end = BoundaryResult(Fraction(assignment.end_page + 1), "exact", ("source-input",))
    return PageRange(
        edition=edition,
        start_page=assignment.start_page,
        end_page=assignment.end_page,
        status="exact",
        start_boundary=start,
        end_boundary=end,
    )


def _target_range(plan: Plan, assignment: Assignment, edition: Edition) -> PageRange:
    boundaries = _boundaries(plan, edition)
    start = _map_boundary(assignment.start_page, boundaries)
    end = _map_boundary(assignment.end_page + 1, boundaries)
    start_page = max(edition.first_page, min(edition.last_page, _floor(start.value)))
    end_page = max(edition.first_page, min(edition.last_page, _ceil(end.value) - 1))
    status: BoundaryStatus = (
        "exact" if start.status == "exact" and end.status == "exact" else "interpolated"
    )
    return PageRange(
        edition=edition,
        start_page=start_page,
        end_page=end_page,
        status=status,
        start_boundary=start,
        end_boundary=end,
    )


def map_plan(plan: Plan) -> Crosswalk:
    """Map every assignment into every edition in declared edition order."""

    source = plan.edition(plan.source_edition)
    mapped: list[MappedAssignment] = []
    for assignment in plan.assignments:
        ranges = tuple(
            _source_range(assignment, edition)
            if edition.id == source.id
            else _target_range(plan, assignment, edition)
            for edition in plan.editions
        )
        mapped.append(MappedAssignment(assignment=assignment, ranges=ranges))
    return Crosswalk(plan=plan, assignments=tuple(mapped))
