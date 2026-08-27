# EditionBridge: mixed-edition reading assignments

## Problem statement

How might we let a teacher or reading-group organizer publish one page-based reading
plan that remains usable across several print editions, without copying copyrighted
text or hiding uncertainty behind a whole-book percentage?

## Recommended direction

Build a small offline compiler for user-supplied edition bounds, shared structural
anchors, and source-edition assignments. It produces a cross-edition handout and
machine-readable evidence. Shared anchors make local page-density changes visible;
the output distinguishes exact anchor boundaries from interpolated boundaries.

The riskiest assumption is that organizers can collect a short list of chapter or
section start pages. The committed three-edition fixture tests whether that modest
input is enough to turn four assignments into a useful handout in under 60 seconds.

## Key assumptions to validate

- [ ] Organizers can enter page bounds and at least two shared landmarks per edition.
- [ ] Exact/interpolated labels are clearer than a false single-number conversion.
- [ ] Markdown, CSV, JSON, and a self-contained HTML handout cover the initial workflow.

## MVP scope

- Strict JSON schema for one work, 2–8 editions, shared landmarks, and assignments.
- Monotone validation and local piecewise-linear mapping with rational arithmetic.
- Exact/interpolated status plus supporting anchor IDs for every boundary.
- Human and machine-readable outputs from one CLI command.
- Success, boundary, and failure fixtures; package, CI, and clean-install verification.

## Not doing (and why)

- PDF, EPUB, OCR, or ISBN ingestion — increases dependency, copyright, and parsing scope.
- Full-text alignment — solves textual criticism, not a 60-second organizer workflow.
- Automatic title matching — ambiguous matches should not silently become evidence.
- Accounts, cloud sync, discussion, or progress tracking — ordinary book-club software.
- Schedule generation — v0.1 converts an existing plan; it does not invent one.

## Open questions resolved for v0.1

- JSON is the only input format; CSV applies to output only.
- All editions must contain every explicit anchor.
- Work start/end are declared content bounds and become implicit anchors.
- An existing output directory is an error, preserving prior evidence.
