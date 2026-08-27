"""Strict input parsing and the validated EditionBridge domain model."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


class InputError(ValueError):
    """An actionable error in user-provided input."""


@dataclass(frozen=True)
class Work:
    title: str
    language: str


@dataclass(frozen=True)
class Edition:
    id: str
    label: str
    first_page: int
    last_page: int


@dataclass(frozen=True)
class Anchor:
    id: str
    label: str
    pages: dict[str, int]


@dataclass(frozen=True)
class Assignment:
    id: str
    label: str
    start_page: int
    end_page: int


@dataclass(frozen=True)
class Plan:
    work: Work
    source_edition: str
    editions: tuple[Edition, ...]
    anchors: tuple[Anchor, ...]
    assignments: tuple[Assignment, ...]

    def edition(self, edition_id: str) -> Edition:
        return next(edition for edition in self.editions if edition.id == edition_id)


def _fail(problem: str, fix: str) -> InputError:
    return InputError(f"{problem} Fix: {fix}")


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _fail(
                f"Duplicate JSON key '{key}'.",
                "Remove the duplicate key so each field has one unambiguous value.",
            )
        result[key] = value
    return result


def _object(value: object, context: str) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise _fail(f"{context} must be a JSON object.", "Replace it with an object.")
    return value


def _array(value: object, context: str) -> list[object]:
    if not isinstance(value, list):
        raise _fail(f"{context} must be a JSON array.", "Replace it with an array.")
    return value


def _fields(
    value: dict[str, object], *, context: str, required: set[str], optional: set[str] | None = None
) -> None:
    allowed = required | (optional or set())
    unknown = sorted(value.keys() - allowed)
    if unknown:
        raise _fail(
            f"Unknown field '{unknown[0]}' in {context}.",
            "Remove it or use a field documented in docs/spec.md.",
        )
    missing = sorted(required - value.keys())
    if missing:
        raise _fail(
            f"Missing field '{missing[0]}' in {context}.",
            "Add the required field documented in docs/spec.md.",
        )


def _text(value: object, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise _fail(f"{context} must be a non-empty string.", "Provide a visible text value.")
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        raise _fail(
            f"{context} contains a control character.",
            "Remove terminal controls, tabs, and line breaks from text fields.",
        )
    if value != value.strip():
        raise _fail(f"{context} has leading or trailing whitespace.", "Remove that whitespace.")
    return value


def _integer(value: object, context: str) -> int:
    if type(value) is not int:
        raise _fail(f"{context} must be an integer.", "Provide an Arabic-numeral whole page.")
    return value


def _unique_ids(values: list[str], context: str) -> None:
    seen: set[str] = set()
    for value in values:
        if value in seen:
            raise _fail(f"Duplicate {context} ID '{value}'.", f"Give every {context} a unique ID.")
        seen.add(value)


def _parse_work(value: object) -> Work:
    raw = _object(value, "work")
    _fields(raw, context="work", required={"title", "language"})
    return Work(
        title=_text(raw["title"], "work.title"), language=_text(raw["language"], "work.language")
    )


def _parse_editions(value: object) -> tuple[Edition, ...]:
    items = _array(value, "editions")
    if not 2 <= len(items) <= 8:
        raise _fail("editions must contain 2 to 8 entries.", "Add or remove edition entries.")
    editions: list[Edition] = []
    for index, item in enumerate(items):
        context = f"editions[{index}]"
        raw = _object(item, context)
        _fields(raw, context=context, required={"id", "label", "first_page", "last_page"})
        first_page = _integer(raw["first_page"], f"{context}.first_page")
        last_page = _integer(raw["last_page"], f"{context}.last_page")
        if first_page < 1 or last_page < first_page:
            raise _fail(
                f"{context} has invalid page bounds {first_page}..{last_page}.",
                "Use positive pages with first_page less than or equal to last_page.",
            )
        editions.append(
            Edition(
                id=_text(raw["id"], f"{context}.id"),
                label=_text(raw["label"], f"{context}.label"),
                first_page=first_page,
                last_page=last_page,
            )
        )
    _unique_ids([edition.id for edition in editions], "edition")
    return tuple(editions)


def _parse_anchors(value: object, editions: tuple[Edition, ...]) -> tuple[Anchor, ...]:
    items = _array(value, "anchors")
    if len(items) < 2:
        raise _fail("anchors must contain at least two entries.", "Add two shared landmarks.")
    edition_by_id = {edition.id: edition for edition in editions}
    anchors: list[Anchor] = []
    for index, item in enumerate(items):
        context = f"anchors[{index}]"
        raw = _object(item, context)
        _fields(raw, context=context, required={"id", "label", "pages"})
        pages_raw = _object(raw["pages"], f"{context}.pages")
        unknown = sorted(pages_raw.keys() - edition_by_id.keys())
        missing = sorted(edition_by_id.keys() - pages_raw.keys())
        if unknown:
            raise _fail(
                f"Anchor '{raw['id']}' references unknown edition '{unknown[0]}'.",
                "Remove it or declare that edition.",
            )
        if missing:
            raise _fail(
                f"Anchor '{raw['id']}' has no page for edition '{missing[0]}'.",
                "Add that edition's verified landmark page.",
            )
        pages: dict[str, int] = {}
        for edition_id, page_value in pages_raw.items():
            page = _integer(page_value, f"{context}.pages.{edition_id}")
            edition = edition_by_id[edition_id]
            if not edition.first_page <= page <= edition.last_page:
                raise _fail(
                    f"Anchor '{raw['id']}' page {page} is outside edition '{edition_id}'.",
                    f"Use a page from {edition.first_page} through {edition.last_page}.",
                )
            pages[edition_id] = page
        anchors.append(
            Anchor(
                id=_text(raw["id"], f"{context}.id"),
                label=_text(raw["label"], f"{context}.label"),
                pages=pages,
            )
        )
    _unique_ids([anchor.id for anchor in anchors], "anchor")
    for edition in editions:
        previous = edition.first_page - 1
        for anchor in anchors:
            page = anchor.pages[edition.id]
            if page <= previous:
                raise _fail(
                    f"Anchor '{anchor.id}' is not strictly increasing in edition '{edition.id}'.",
                    "Correct the page, reorder the anchors, or remove an incompatible edition.",
                )
            previous = page
    return tuple(anchors)


def _parse_assignments(value: object, source: Edition) -> tuple[Assignment, ...]:
    items = _array(value, "assignments")
    if not items:
        raise _fail("assignments must contain at least one entry.", "Add a source page range.")
    assignments: list[Assignment] = []
    for index, item in enumerate(items):
        context = f"assignments[{index}]"
        raw = _object(item, context)
        _fields(raw, context=context, required={"id", "label", "start_page", "end_page"})
        assignment_id = _text(raw["id"], f"{context}.id")
        start_page = _integer(raw["start_page"], f"{context}.start_page")
        end_page = _integer(raw["end_page"], f"{context}.end_page")
        if start_page > end_page:
            raise _fail(
                f"Assignment '{assignment_id}' starts after it ends.",
                "Use start_page less than or equal to end_page.",
            )
        if start_page < source.first_page or end_page > source.last_page:
            raise _fail(
                f"Assignment '{assignment_id}' is outside the declared content pages.",
                f"Use pages {source.first_page} through {source.last_page} or correct the bounds.",
            )
        assignments.append(
            Assignment(
                id=assignment_id,
                label=_text(raw["label"], f"{context}.label"),
                start_page=start_page,
                end_page=end_page,
            )
        )
    _unique_ids([assignment.id for assignment in assignments], "assignment")
    return tuple(assignments)


def load_plan(path: Path) -> Plan:
    """Read and strictly validate an EditionBridge JSON plan."""

    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise _fail(
            f"Cannot read UTF-8 input '{path}': {error}.", "Check the path and encoding."
        ) from error
    try:
        parsed: object = json.loads(text, object_pairs_hook=_unique_object)
    except json.JSONDecodeError as error:
        raise _fail(
            f"Invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}.",
            "Correct the JSON syntax.",
        ) from error
    raw = _object(parsed, "plan")
    _fields(
        raw,
        context="plan",
        required={
            "schema_version",
            "work",
            "source_edition",
            "editions",
            "anchors",
            "assignments",
        },
    )
    schema_version = _integer(raw["schema_version"], "schema_version")
    if schema_version != 1:
        raise _fail(
            f"Unsupported schema_version {schema_version}.", "Use schema_version 1 for v0.1.0."
        )
    work = _parse_work(raw["work"])
    editions = _parse_editions(raw["editions"])
    source_edition = _text(raw["source_edition"], "source_edition")
    edition_by_id = {edition.id: edition for edition in editions}
    if source_edition not in edition_by_id:
        raise _fail(
            f"source_edition '{source_edition}' is not declared.",
            "Set source_edition to one of the edition IDs.",
        )
    anchors = _parse_anchors(raw["anchors"], editions)
    assignments = _parse_assignments(raw["assignments"], edition_by_id[source_edition])
    return Plan(
        work=work,
        source_edition=source_edition,
        editions=editions,
        anchors=anchors,
        assignments=assignments,
    )
