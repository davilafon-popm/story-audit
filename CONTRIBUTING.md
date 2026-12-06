# Contributing

Thanks for helping improve story-audit.

- Open an issue first for new checks, categories or scoring changes.
- **Shared contracts:** `reference/check-catalog.md` and `reference/findings-format.md` are shared word for word with [story-forge](https://github.com/davilafon-popm/story-forge). Change both repositories in the same release, or neither. Check IDs are never renumbered or reused.
- Every finding that a Product Owner rejects because it was wrong is a good new case for `evals/`.
- Never commit real team profiles, audit records, QA ledgers, company names, sites or ticket keys. Run `python tools/sanitize_check.py` (add private terms to a git-ignored `.sanitize-denylist`).
- Before a pull request: `python tools/validate_plugin.py`, `python tools/check_references.py`, `ruff check .`, `pytest -q tests`.
