# Differentiation research (2026-08-27)

This record combines a read-only inventory of `D:\我的\GitHub`, prior project memory,
multiple GitHub/Web searches, and actual README review. It does **not** claim that all
of GitHub has no similar project; it states what this dated search found.

## Local inventory boundary

The workspace already contains more than 200 independent projects and is especially
dense in developer checks, evidence compilers, constraint solvers, physical layout,
media preflight, and local-first household tools. Directly excluded concepts include
another README/CI/API linter, generic packing or scheduling solver, print-layout check,
product audit, Codex Pet, and the previously researched Syncuisine cooking scheduler.

The inventory changed during research because unrelated tasks added incomplete folders.
`editionbridge` did not exist locally when selected, and no local README described
multi-edition reading-assignment conversion.

## Candidates from different domains

| Candidate | Domain | Value | Differentiation | 60-second MVP | Maintenance | Decision |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| EditionBridge | education/publishing | High | High | High | Low | **Selected** |
| bicycle axle-load repair planner | cycling/statics | High | Medium | High | Medium | Rejected: another physical constraint solver locally; safety boundary raises cost |
| EAF timeline auditor | field linguistics | Medium | Medium | Medium | High | Rejected: ELAN tier semantics and evolving EAF variants enlarge v0.1 beyond the demo |
| pollinator bloom-gap planner | gardening/ecology | Medium | Medium | High | High | Rejected: direct seasonal-gap tools exist; useful data is regional and costly to maintain |

Two tempting ideas were rejected before scoring: a GPX hiking turnaround planner is
directly covered by `ak91hu/hiker-aid`, and obstacle-aware gallery-wall layout plus
printable nail guides is directly covered by `samG4/gallery-wall-planner`.

The bicycle candidate survived web research only when framed as discrete cargo-location
assignment plus static axle reactions and minimum-move repairs; nevertheless, its product
shape remains close to local `onebag-solver`, `ClassCarry`, and `SofaPilot`. EAF auditing
is locally novel, but `pympi` already models ELAN tiers, references, gaps, and overlaps;
shipping a trustworthy general audit would require substantially more format semantics.

ADIF log auditing was also considered and rejected after reading
`flwyd/adif-multitool`: it already validates, fixes, converts, filters, and finds duplicate
QSOs. BibTeX consistency was rejected because `bibtex-tidy`, `fixbib`, and related tools
already cover duplicate identifiers, keys, cleanup, and verification.

## Selected problem evidence

Mixed-edition page coordination is a real, repeated workaround rather than an invented
feature:

- A Berkeley syllabus manually maintains separate third- and fourth-edition page ranges:
  https://tbp.studentorg.berkeley.edu/syllabi/1204/download/
- Toronto course guidance describes old-edition page cross-checking as time-consuming:
  https://www.economics.utoronto.ca/index.php/index/teaching/downloadCourseOutline/3580/55945
- A Michigan State syllabus warns that older editions reorder chapters and pages:
  https://psychology.msu.edu/_assets/pdfs/undergrad-syllabi-summer2020/psy280-summer12020.pdf
- The W3C EPUB locator work lists teachers and book clubs sharing stable locations as
  explicit use cases: https://github.com/w3c/epub-specs/blob/main/epub33/locators/index.html

## Closest projects and concrete differences

The following README pages were opened and read, not inferred from search summaries.

1. **mfbergmann/epub2pdf**
   - https://github.com/mfbergmann/epub2pdf
   - Reads an existing print page-list from one EPUB and produces a print-paginated PDF.
   - EditionBridge accepts no book file and converts one organizer's assignments across
     several user-described print editions.

2. **Thertzlor/epub-print-page-approximator**
   - https://github.com/Thertzlor/epub-print-page-approximator
   - Inserts estimated page-list markers into one EPUB using character, line, or word density.
   - EditionBridge uses verified cross-edition structural anchors and never rewrites an ebook.

3. **tthkbw/epub_pager**
   - https://github.com/tthkbw/epub_pager
   - Generates or displays pagination inside one EPUB.
   - EditionBridge's output is a multi-edition reading handout with per-boundary audit status.

4. **wordtreefoundation/bomdb**
   - https://github.com/wordtreefoundation/bomdb
   - Stores and aligns full versions of one specific scripture to a canonical verse system.
   - EditionBridge is corpus-agnostic, requires no text, and translates schedules rather
     than performing textual criticism.

5. **m7mdyahia/shamela-bok-analyzer**
   - https://github.com/m7mdyahia/shamela-bok-analyzer
   - Preserves pre-existing parallel-page metadata from Shamela `.bok` files in SQLite.
   - EditionBridge creates mappings from user-entered shared landmarks and works with
     ordinary editions that have no embedded parallel-page data.

6. **benmneb/pts-converter**
   - https://github.com/benmneb/pts-converter
   - Resolves a fixed Pali Text Society reference database for a defined religious corpus.
   - EditionBridge lets a group define any compatible work and converts batches of assignments.

7. **interedition/collatex**
   - https://github.com/interedition/collatex
   - Token-level full-text collation for textual variants and transpositions.
   - EditionBridge deliberately avoids full text and reports simple local page estimates.

8. **Nawfay/bookclub**
   - https://github.com/Nawfay/bookclub
   - Tracks books, reading goals, progress, and notes in a hosted full-stack application.
   - EditionBridge has no account or tracker; it solves the page-crosswalk step and exits.

The commercial iOS Book Converter is the nearest workflow-level product: it accepts two
edition page bounds and makes a proportional table. EditionBridge differs by supporting
multiple editions, local anchor segments, batch assignments, and explicit incompatibility
instead of one whole-book ratio:
https://apps.apple.com/us/app/book-converter/id1560701912

## Why EditionBridge won

- Clear user and workaround: one organizer, several physical editions, manually duplicated ranges.
- Distinct input: edition bounds, shared landmarks, and an existing assignment list.
- Distinct logic: strict monotone validation and local piecewise mapping, not full-text alignment.
- Distinct output: one auditable cross-edition plan, not an ebook, database, or progress tracker.
- No network, account, copyrighted corpus, or regional dataset to maintain.
- A committed fixture demonstrates the whole value in one command.

## Honest novelty statement

This search found adjacent ebook pagination, corpus-specific reference conversion,
full-text collation, and book-club tracking. It did not find a general open-source tool
with EditionBridge's exact anchor-to-assignment workflow. That is a dated, bounded
research result—not a guarantee that no similar repository exists.
