# Contributing

Thanks for helping improve story-audit.

- Open an issue first for new checks, categories or scoring changes.
- **Shared contracts:** `reference/check-catalog.md` and `reference/findings-format.md` are shared word for word with [story-forge](https://github.com/davilafon-popm/story-forge). Change both repositories in the same release, or neither. Check IDs are never renumbered or reused.
- Every finding that a Product Owner rejects because it was wrong is a good new case for `evals/`.
- Never commit real team profiles, audit records, QA ledgers, company names, sites or ticket keys. Run `python tools/sanitize_check.py` (add private terms to a git-ignored `.sanitize-denylist`).
- Before a pull request: `python tools/validate_plugin.py`, `python tools/check_references.py`, `ruff check .`, `pytest -q tests` (or all at once with `python tools/release.py`).

## Releasing

`python tools/release.py --evals` runs every check (structure, paths, shared contracts in strict mode, sensitive data, ruff, pytest, `claude plugin validate`, `claude plugin eval`) and builds `dist/story-audit.plugin` from the last commit; the same commit always gives the same bytes. With `--publish` and an authenticated `gh` it creates the release `vX.Y.Z` with that file; otherwise it prints the manual steps.

The shared files (`reference/ecosystem.md`, `reference/findings-format.md`, `reference/check-catalog.md`, `reference/schemas/`, `scripts/build_brief.py`, `scripts/schema_check.py`, `tools/check_shared_contracts.py`, `tools/release.py`) change in every repository of the ecosystem in the same release. CI only warns about differences on push, because the repositories are published one after another, and fails on the release.
