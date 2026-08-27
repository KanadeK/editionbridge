# EditionBridge

**Let every edition join the same reading assignment.**

EditionBridge is an offline command-line tool for teachers, book clubs, and study
groups whose readers own different print editions of the same work. It uses shared
structural landmarks—chapter starts, section starts, or other verified anchors—to
convert page assignments from one edition into auditable page ranges for every
edition in the group.

It does not ingest book text, scrape ISBN data, or pretend that a whole-book page
ratio is reliable. A boundary on a shared anchor is reported as exact; a boundary
between anchors is explicitly reported as an interpolation with the anchors that
support it. Reordered or contradictory landmarks fail with a repair message.

## 60-second quick start

```bash
uv sync --locked
uv run editionbridge validate examples/three-editions.json
uv run editionbridge compile examples/three-editions.json --out artifacts/demo
```

The compile command will create:

- `reading-plan.md` for people;
- `reading-plan.csv` for spreadsheets;
- `reading-plan.json` for automation;
- `reading-plan.html` for a self-contained visual handout.

## Input and output

The JSON input names the source edition, page bounds for every edition, shared
landmarks, and the source edition's reading assignments:

```json
{
  "schema_version": 1,
  "work": {"title": "The Lantern House", "language": "en"},
  "source_edition": "club-paperback",
  "editions": [
    {"id": "club-paperback", "label": "Club paperback", "first_page": 1, "last_page": 240},
    {"id": "school-hardcover", "label": "School hardcover", "first_page": 7, "last_page": 278}
  ],
  "anchors": [
    {"id": "chapter-1", "label": "Chapter 1", "pages": {"club-paperback": 1, "school-hardcover": 7}},
    {"id": "chapter-2", "label": "Chapter 2", "pages": {"club-paperback": 36, "school-hardcover": 48}}
  ],
  "assignments": [
    {"id": "week-1", "label": "Week 1", "start_page": 1, "end_page": 35}
  ]
}
```

Each converted range says whether both boundaries are `exact` or whether at least
one boundary is `interpolated`. Interpolated results include the surrounding anchor
IDs; they are estimates, not claims about exact textual equivalence.

For the committed three-edition example, the first two assignments become:

| Assignment | Club paperback | School hardcover | Large-print edition |
| --- | --- | --- | --- |
| Week 1 | 1-35 (`exact`) | 7-47 (`exact`) | 15-61 (`exact`) |
| Week 2 | 36-74 (`exact`) | 48-92 (`interpolated`) | 62-121 (`interpolated`) |

The generated JSON also records the exact rational boundary values and supporting
anchor IDs; Markdown, CSV, and HTML carry the same rounded page ranges.

## Who this is for

- instructors allowing older or cheaper editions of a textbook;
- book-club organizers coordinating mixed paperback, hardcover, and large-print copies;
- study groups that already know shared chapter or section starts but need one handout.

## Installation

The v0.1.0 GitHub Release contains a universal wheel and source archive. Install the
wheel directly:

```bash
uv tool install https://github.com/KanadeK/editionbridge/releases/download/v0.1.0/editionbridge-0.1.0-py3-none-any.whl
editionbridge --version
```

From a clone:

```bash
uv sync --locked
uv run editionbridge --help
```

## How mapping works

EditionBridge treats printed pages as half-open content intervals. Shared landmark
starts and declared work bounds form a monotone piecewise map. It converts each
assignment boundary inside the local pair of anchors with exact rational arithmetic,
then rounds outward so the reported target range does not narrow the estimate.

The method is intentionally local: a long appendix in one edition does not distort
an earlier chapter. Validation rejects non-increasing anchors because silently
mapping reordered or incompatible editions would be worse than producing no result.

## Known limitations

- Results are reliable at verified anchors; pages between anchors are estimates.
- v0.1 requires every anchor to have a page in every edition.
- Arabic-numeral integer pages only; Roman-numeral front matter is outside the model.
- Translations, abridgements, merged chapters, and major revisions may be incompatible.
- Correctness depends on the page bounds and landmarks supplied by the user.
- EditionBridge does not process, store, or distribute copyrighted book text.

## Troubleshooting

`Anchor ... is not strictly increasing`
: The editions do not preserve that landmark order, or a page was entered incorrectly.
  Fix the page, remove the incompatible edition, or use a compatible sequence of anchors.

`Output directory already exists`
: EditionBridge refuses to overwrite prior evidence. Choose a new `--out` directory or
  move the old result aside.

`Assignment ... is outside the declared content pages`
: Correct the source page range or update the source edition's `first_page` and
  `last_page` to the actual content bounds.

`uv` is not installed
: Install [uv](https://docs.astral.sh/uv/) or install the released wheel with another
  Python 3.11+ package installer.

## Development and acceptance

One command runs formatting checks, lint, strict typing, unit and integration tests,
examples, build, clean wheel installation, and the installed console entry point:

```bash
uv run python scripts/check.py
```

The same command is the GitHub Actions gate. See [the specification](docs/spec.md),
[research record](docs/research.md), [implementation plan](tasks/plan.md), and
[changelog](CHANGELOG.md).

## License

MIT
