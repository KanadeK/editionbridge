# Spec: EditionBridge v0.1.0

## Assumptions

1. Editions contain the same work in the same structural order between declared anchors.
2. `first_page` and `last_page` bound equivalent main content, excluding unrelated front matter.
3. Users prefer transparent local estimates over uploading full text to a hosted service.
4. GitHub Releases, rather than PyPI, is the v0.1.0 distribution channel.

The user has explicitly authorized routine product choices and instructed autonomous
execution, so these assumptions do not create a confirmation pause. A contradiction
found in evidence must still fail visibly.

## Objective

Create a zero-runtime-dependency Python CLI that converts inclusive page assignments
from one print edition into page ranges for 2–8 declared editions using shared monotone
landmarks. The primary users are teachers, book clubs, and study groups. Success means
a real JSON input produces deterministic Markdown, CSV, JSON, and HTML output; invalid
or incompatible inputs produce an actionable message and no output directory.

## Functional contract

### Input

- UTF-8 JSON object with `schema_version: 1`.
- One work title/language, one source edition ID, 2–8 editions, at least two explicit
  anchors, and at least one assignment.
- Edition IDs, anchor IDs, and assignment IDs are unique non-empty identifiers.
- Edition page bounds are positive integers with `first_page <= last_page`.
- Every anchor supplies one in-bounds integer page per edition.
- Anchor pages are strictly increasing in every edition.
- Assignments are inclusive source page ranges inside the source content bounds.
- Unknown keys, duplicate JSON keys, missing values, booleans masquerading as integers,
  and malformed JSON are errors at the input boundary.

### Mapping

- Each edition has implicit half-open boundaries at `first_page` and `last_page + 1`.
- Explicit anchor pages are page-start boundaries between those endpoints.
- A source page range `p..q` is the half-open interval `[p, q+1)`.
- Each endpoint maps through the source segment's local linear function to a target
  edition using `fractions.Fraction`.
- Target output rounds outward: `floor(mapped_start)` through
  `ceil(mapped_end_exclusive) - 1`, clamped to declared content bounds.
- An endpoint exactly on an implicit or explicit anchor is `exact`; otherwise it is
  `interpolated` and names the two surrounding anchors.
- A target range is `exact` only when both endpoints are exact.

### CLI and exits

- `editionbridge validate INPUT`: validate and print a concise summary.
- `editionbridge compile INPUT --out DIRECTORY`: validate, map, render all four files,
  then create a new output directory and write them.
- `editionbridge --version`: print `editionbridge 0.1.0`.
- Exit `0` for success and `2` for invalid user input, I/O errors, or output collision.
- Expected boundary errors are concise and include `Fix:`. Unexpected errors surface.

## Tech stack

- Python 3.11–3.14; runtime uses only the standard library.
- Hatchling builds a universal wheel and source distribution.
- pytest/coverage, Ruff, and strict mypy are development-only dependencies locked by uv.
- GitHub Actions runs the same `scripts/check.py` gate on Ubuntu and Windows.

## Commands

```text
Setup:       uv sync --locked
Focused:     uv run pytest tests/test_mapping.py -q
Tests:       uv run pytest --cov=editionbridge --cov-branch --cov-report=term-missing
Format:      uv run ruff format --check .
Lint:        uv run ruff check .
Types:       uv run mypy src
Build:       uv build
Full gate:   uv run python scripts/check.py
Demo:        uv run editionbridge compile examples/three-editions.json --out artifacts/demo
```

## Project structure

```text
src/editionbridge/   Package, validation, mapping, rendering, and CLI
tests/               Unit and integration tests
examples/            Success, boundary, and invalid-order inputs
docs/                Research, idea one-pager, and this specification
tasks/               Execution plan and live checklist
scripts/check.py      Single local/CI/release acceptance command
.github/workflows/    CI using the same gate
```

## Code style

Straightforward typed functions, immutable dataclasses, and domain names are preferred:

```python
def map_boundary(source_page: int, source: Edition, target: Edition) -> BoundaryResult:
    segment = locate_segment(source_page, source)
    mapped = interpolate(source_page, segment.source, segment.for_target(target.id))
    return BoundaryResult(page=mapped, basis=segment.basis(source_page))
```

No speculative abstraction, catch-all exception, silent default, or hidden fallback.

## Testing strategy

- Unit tests for strict JSON/schema validation and exact rational segment mapping.
- Boundary tests for first/last pages, exact anchors, outward rounding, and compression.
- Failure tests for duplicate keys, unknown keys/IDs, order reversal, bad ranges, and
  existing output directories.
- Integration tests run the real CLI for validate/compile success and invalid input.
- Release gate builds wheel/sdist, installs the wheel into a fresh virtual environment,
  and runs the installed console entry point on the real example.
- Coverage floor: 90% branch coverage; no skipped tests.

## Boundaries

- Always: validate external JSON and paths, preserve deterministic output, run the full
  gate before release, and disclose interpolation.
- Authorized: routine dependency installation, CI/release configuration, public repo,
  tag, Release, assets, and Gmail after remote verification.
- Never: ingest or distribute book text, claim semantic identity between editions,
  overwrite an existing output directory, commit secrets, skip a failing gate, or use
  the outer `D:\我的\GitHub` worktree as this project repository.

## Success criteria

- Real input → monotone piecewise mapping → four deterministic output files.
- Success, edge, and failure fixtures behave as documented.
- Format, lint, strict types, tests, build, clean wheel install, installed CLI, README
  commands, and CI all pass through one gate.
- Public `KanadeK/editionbridge` default branch contains the final clean commit.
- GitHub CI passes; annotated `v0.1.0` points to that commit.
- A non-draft GitHub Release contains wheel and sdist assets.
- A fresh remote download installs and runs the example successfully.
- Repository and Release are readable through an unauthenticated public request.
- Author/contributor identity is correct, limitations are published, and Gmail delivery
  is confirmed only after all earlier evidence exists.

## Open questions

None blocking for v0.1.0. YAML/CSV input and title-assisted anchor matching are deferred.
