"""Deterministic Markdown, CSV, JSON, and HTML renderers."""

from __future__ import annotations

import csv
import html
import io
import json
from fractions import Fraction

from editionbridge.mapping import BoundaryResult, Crosswalk, PageRange


def _fraction_text(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def _basis(boundary: BoundaryResult) -> str:
    return " -> ".join(boundary.anchor_ids)


def _boundary_document(boundary: BoundaryResult) -> dict[str, object]:
    return {
        "status": boundary.status,
        "value": _fraction_text(boundary.value),
        "anchors": list(boundary.anchor_ids),
    }


def _range_document(page_range: PageRange) -> dict[str, object]:
    return {
        "edition_id": page_range.edition.id,
        "edition_label": page_range.edition.label,
        "pages": {"start": page_range.start_page, "end": page_range.end_page},
        "status": page_range.status,
        "boundaries": {
            "start": _boundary_document(page_range.start_boundary),
            "end": _boundary_document(page_range.end_boundary),
        },
    }


def _render_json(crosswalk: Crosswalk) -> str:
    document = {
        "schema_version": 1,
        "generated_by": "EditionBridge 0.1.0",
        "work": {
            "title": crosswalk.plan.work.title,
            "language": crosswalk.plan.work.language,
        },
        "source_edition": crosswalk.plan.source_edition,
        "mapping": {
            "interval": "source inclusive pages mapped as half-open boundaries",
            "arithmetic": "exact rational piecewise interpolation",
            "rounding": "outward",
        },
        "assignments": [
            {
                "id": mapped.assignment.id,
                "label": mapped.assignment.label,
                "source_pages": {
                    "start": mapped.assignment.start_page,
                    "end": mapped.assignment.end_page,
                },
                "editions": [_range_document(page_range) for page_range in mapped.ranges],
            }
            for mapped in crosswalk.assignments
        ],
    }
    return json.dumps(document, ensure_ascii=False, indent=2) + "\n"


def _csv_safe(value: str) -> str:
    if value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def _render_csv(crosswalk: Crosswalk) -> str:
    output = io.StringIO(newline="")
    fields = [
        "assignment_id",
        "assignment_label",
        "edition_id",
        "edition_label",
        "pages",
        "status",
        "start_basis",
        "end_basis",
    ]
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for mapped in crosswalk.assignments:
        for page_range in mapped.ranges:
            writer.writerow(
                {
                    "assignment_id": _csv_safe(mapped.assignment.id),
                    "assignment_label": _csv_safe(mapped.assignment.label),
                    "edition_id": _csv_safe(page_range.edition.id),
                    "edition_label": _csv_safe(page_range.edition.label),
                    "pages": f"{page_range.start_page}-{page_range.end_page}",
                    "status": page_range.status,
                    "start_basis": _csv_safe(_basis(page_range.start_boundary)),
                    "end_basis": _csv_safe(_basis(page_range.end_boundary)),
                }
            )
    return output.getvalue()


def _markdown_text(value: str) -> str:
    escaped = html.escape(value, quote=False).replace("`", "&#96;")
    return escaped.replace("\\", "\\\\").replace("|", "\\|")


def _render_markdown(crosswalk: Crosswalk) -> str:
    source = crosswalk.plan.edition(crosswalk.plan.source_edition)
    lines = [
        f"# Reading plan: {_markdown_text(crosswalk.plan.work.title)}",
        "",
        f"Source edition: {_markdown_text(source.label)} (`{_markdown_text(source.id)}`)",
        "",
        "> Interpolated ranges are outward-rounded estimates supported by the named landmarks.",
        "",
        "| Assignment | Edition | Pages | Result | Boundary evidence |",
        "|---|---|---:|---|---|",
    ]
    for mapped in crosswalk.assignments:
        for page_range in mapped.ranges:
            result = "exact" if page_range.status == "exact" else "interpolated estimate"
            evidence = (
                f"start: {_basis(page_range.start_boundary)}; "
                f"end: {_basis(page_range.end_boundary)}"
            )
            lines.append(
                "| "
                + " | ".join(
                    [
                        _markdown_text(mapped.assignment.label),
                        _markdown_text(page_range.edition.label),
                        f"{page_range.start_page}-{page_range.end_page}",
                        result,
                        _markdown_text(evidence),
                    ]
                )
                + " |"
            )
    lines.extend(
        [
            "",
            "Generated by EditionBridge 0.1.0. Verify interpolated ranges against the book "
            "before distributing the plan.",
            "",
        ]
    )
    return "\n".join(lines)


def _render_html(crosswalk: Crosswalk) -> str:
    source = crosswalk.plan.edition(crosswalk.plan.source_edition)
    rows: list[str] = []
    for mapped in crosswalk.assignments:
        for page_range in mapped.ranges:
            result = "exact" if page_range.status == "exact" else "interpolated estimate"
            evidence = (
                f"start: {_basis(page_range.start_boundary)}; "
                f"end: {_basis(page_range.end_boundary)}"
            )
            rows.append(
                "<tr>"
                f'<th scope="row">{html.escape(mapped.assignment.label)}</th>'
                f"<td>{html.escape(page_range.edition.label)}</td>"
                f"<td>{page_range.start_page}-{page_range.end_page}</td>"
                f'<td><span class="{page_range.status}">{result}</span></td>'
                f"<td>{html.escape(evidence)}</td>"
                "</tr>"
            )
    return f"""<!doctype html>
<html lang="{html.escape(crosswalk.plan.work.language, quote=True)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Reading plan: {html.escape(crosswalk.plan.work.title)}</title>
  <style>
    :root {{ color-scheme: light; font-family: system-ui, sans-serif; }}
    body {{ max-width: 72rem; margin: 3rem auto; padding: 0 1rem; color: #1d2939; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ padding: .7rem; border: 1px solid #cfd8e3; text-align: left; }}
    thead {{ background: #eef3f8; }}
    .exact {{ color: #176b3a; font-weight: 700; }}
    .interpolated {{ color: #9a4d00; font-weight: 700; }}
    .notice {{ border-left: .3rem solid #d97706; padding: .7rem 1rem; background: #fff8eb; }}
  </style>
</head>
<body>
  <main>
    <h1>Reading plan: {html.escape(crosswalk.plan.work.title)}</h1>
    <p>Source edition: {html.escape(source.label)} (<code>{html.escape(source.id)}</code>)</p>
    <p class="notice">
      Interpolated ranges are outward-rounded estimates supported by the named landmarks.
    </p>
    <table>
      <thead>
        <tr>
          <th>Assignment</th><th>Edition</th><th>Pages</th>
          <th>Result</th><th>Boundary evidence</th>
        </tr>
      </thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
    <p>
      Generated by EditionBridge 0.1.0. Verify interpolated ranges against the book
      before distributing the plan.
    </p>
  </main>
</body>
</html>
"""


def render_crosswalk(crosswalk: Crosswalk) -> dict[str, str]:
    """Render every v0.1.0 artifact without writing to disk."""

    return {
        "reading-plan.md": _render_markdown(crosswalk),
        "reading-plan.csv": _render_csv(crosswalk),
        "reading-plan.json": _render_json(crosswalk),
        "reading-plan.html": _render_html(crosswalk),
    }
