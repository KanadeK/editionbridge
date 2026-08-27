# Implementation plan: EditionBridge v0.1.0

## Overview

Build and release a standard-library Python CLI that validates a multi-edition reading
plan, maps inclusive source page ranges through shared landmarks, and emits four
deterministic crosswalk artifacts with transparent exact/interpolated evidence.

## Architecture decisions

- Immutable dataclasses hold the validated domain model.
- Parsing/validation, mapping, rendering, and CLI orchestration remain separate modules.
- `Fraction` preserves exact interpolation; renderers alone choose display/rounding.
- The output directory is created only after validation, mapping, and rendering succeed.
- Runtime has no third-party dependency; uv locks development and build dependencies.

## Phase 1: validated model

- [ ] Task 1: Package/tooling scaffold and strict input tests.
- [ ] Task 2: Implement JSON parsing, model validation, and actionable failures.

### Checkpoint

- [ ] Focused validation tests pass; project formats, lints, and type-checks.

## Phase 2: mapping and artifacts

- [ ] Task 3: Add failing exact/interpolated/boundary mapping tests, then implement mapping.
- [ ] Task 4: Add failing renderer/CLI tests, then implement four outputs and exit contracts.
- [ ] Task 5: Add success, boundary, and invalid fixtures plus 60-second example.

### Checkpoint

- [ ] Real example compiles end to end; invalid example creates no output.

## Phase 3: release gate and documentation

- [ ] Task 6: Implement `scripts/check.py`, package metadata, and locked dependencies.
- [ ] Task 7: Add GitHub Actions using the same gate; finalize README and changelog.
- [ ] Task 8: Review final diff across correctness, simplicity, architecture, security,
  performance, and documentation; repair findings and rerun the gate.

### Checkpoint

- [ ] Full local gate passes, including clean wheel install and installed CLI example.

## Phase 4: remote closure

- [ ] Task 9: Commit, create public repository, push main, and wait for passing CI.
- [ ] Task 10: Tag v0.1.0, publish Release assets, and verify exact tag/commit/assets.
- [ ] Task 11: Download the remote wheel into a fresh environment and run the example.
- [ ] Task 12: Verify public unauthenticated access, author/contributors, clean worktree,
  limitations, then send and confirm Gmail notification.

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Users interpret interpolation as exact text alignment | High | Label every boundary and state supporting anchors/limitations |
| Reordered or abridged edition yields plausible nonsense | High | Strict monotone anchors; fail instead of extrapolating |
| Inclusive page rounding drops content | Medium | Map half-open intervals and round outward with Fraction |
| Windows Unicode/cache behavior breaks tooling | Medium | Repository-local uv cache and cross-platform CI |
| GitHub auth appears invalid in sandbox | Medium | Verify in real credential context; never extract credentials |

## Open questions

None blocking; deferred features stay in the specification's non-goals.
