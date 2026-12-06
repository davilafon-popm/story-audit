# Changelog

## 0.2.0 — 2026-12-06 · own repository

story-audit moves from the story-forge repository (`plugins/story-audit`) to this repository; the plugin itself is unchanged. The plugin is now the repository root, with its own marketplace. story-forge's marketplace keeps listing it from here.

- `tools/check_shared_contracts.py` compares the shared check catalog and findings format with story-forge's copies (strict in CI).
- Own CI (`validate`), tests, sensitive-data scan and contributing guide.

## 0.2.0 — 2026-12-06

Changes from the first real pilot (one story, two QA reviews) and its evaluation.

- **Shared check catalog** `reference/check-catalog.md`: stable IDs Q-01 to Q-41 with moment, default severity, type, "severity by impact" and confidence definitions.
- **`sa-qa`**: QA intake that records every QA point in a ledger, attributes it and lists stories to re-audit.
- **QA attribution** (`reference/qa-attribution.md`): one category per point, owned only by `qa-classifier`; rule-not-cited counts half.
- **Audit package**, **audit records** and **shadow mode**.
- **Score v2** (`scripts/score.py`): grouped by root cause and spread over story size; `--compare` and `--summary`.
- Incremental level 2 in batches (Sonnet) with cross-story checks on Opus; level 3 proposes accepted differences.
- Six evaluation cases in `evals/`.

## 0.1.0 — 2026-12-05

First release, inside the story-forge marketplace: `sa-audit`, `sa-story`, `sa-feature`, `sa-channels`, `sa-findings`; subagents `audit-collector`, `story-auditor`, `qa-classifier`; findings registry shared with story-forge; fixed-formula score.
