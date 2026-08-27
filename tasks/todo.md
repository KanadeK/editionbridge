# EditionBridge v0.1.0 task checklist

- [x] Task 1 — Scaffold package and RED validation tests
  - Acceptance: test collection runs and the new validation tests fail for missing behavior.
  - Verify: `uv run pytest tests/test_model.py -q`
  - Files: `pyproject.toml`, `uv.toml`, `src/editionbridge/__init__.py`, `tests/test_model.py`

- [x] Task 2 — Strict parser and validated model
  - Acceptance: valid input loads; malformed/duplicate/unknown/order errors include repair text.
  - Verify: `uv run pytest tests/test_model.py -q`
  - Files: `src/editionbridge/model.py`, `tests/test_model.py`

- [x] Task 3 — Piecewise mapping
  - Acceptance: anchor endpoints are exact; interior endpoints use rational interpolation;
    inclusive ranges round outward at content bounds.
  - Verify: `uv run pytest tests/test_mapping.py -q`
  - Files: `src/editionbridge/mapping.py`, `tests/test_mapping.py`

- [ ] Task 4 — Outputs and CLI
  - Acceptance: compile writes four deterministic files; validate/compile exits are correct;
    invalid input and existing output preserve clear failure behavior.
  - Verify: `uv run pytest tests/test_render.py tests/test_cli.py -q`
  - Files: `src/editionbridge/render.py`, `src/editionbridge/cli.py`, tests

- [ ] Task 5 — Real fixtures
  - Acceptance: success, boundary, and invalid-order examples exercise documented behavior.
  - Verify: run the three documented CLI commands and assert outputs/exits.
  - Files: `examples/*.json`, integration tests

- [ ] Task 6 — Single release gate
  - Acceptance: format/lint/types/tests/build/clean install/installed CLI all pass.
  - Verify: `uv run python scripts/check.py`
  - Files: `scripts/check.py`, `pyproject.toml`, `uv.lock`

- [ ] Task 7 — CI and release docs
  - Acceptance: GitHub Actions invokes the same gate; README commands and changelog match v0.1.0.
  - Verify: local gate plus workflow syntax/package content checks.
  - Files: `.github/workflows/ci.yml`, `README.md`, `CHANGELOG.md`

- [ ] Task 8 — Final review
  - Acceptance: no unresolved correctness/security/architecture findings; final gate passes.
  - Verify: staged diff review and `uv run python scripts/check.py` after fixes.

- [ ] Tasks 9–12 — Remote release closure
  - Acceptance: public repo/main/CI/tag/Release/assets/fresh remote install/public access/
    contributors/Gmail all have live evidence.
  - Verify: GitHub API/CLI, unauthenticated web fetch, fresh environment, Gmail Sent search.
