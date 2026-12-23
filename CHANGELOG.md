# Changelog

## 0.4.1 — 2026-12-21

- `score.py --trend <records> [--by sprint|epic] [--html trend.html]`: effectiveness per sprint or epic and a self-contained chart page (mean score and share of QA points due to stories). Audit records accept the optional `epic` and `sprint` fields.

## 0.4.0 — 2026-12-09

Integrity, speed and calibration.

- `scripts/build_brief.py` (shared with story-verify) builds the learning brief from the registries; `sa-findings` calls it instead of writing the brief by hand.
- JSON schemas for the audit record, the QA ledger and the verification record (`reference/schemas/`), checked by `scripts/schema_check.py` (shared) and `score.py --check`; `sa-qa` validates the ledger after every intake.
- `score.py --gates` gives the calibration gates (repeatability ≥ 0.90, blocking acceptance ≥ 0.80, other ≥ 0.70) to leave shadow mode.
- `qa-classifier` uses story-verify records as evidence (`fails` → development; `not-verifiable`/`ambiguous` → story gap); the audit package includes the latest verification and a knowledge-base cache.
- `tools/release.py` (shared) runs every check, builds a deterministic `.plugin` and creates the release. CI warns about shared-contract differences on push and is strict on releases.

## 0.3.0 — 2026-12-09

The story ecosystem.

- `reference/ecosystem.md` (shared word for word with story-forge and story-verify): scenarios, shared stores, one defect taxonomy with the safeguard each story must state, the learning brief and the handoffs.
- `sa-qa` and `qa-classifier` give every QA point a defect code besides its category (`defect_type` in the ledger).
- `sa-findings` accepts candidates from story-verify and refreshes the market's learning brief after every decision.
- `reference/findings-format.md` is now shared by the three repositories; `tools/check_shared_contracts.py` compares every shared file with every repository that carries it. The validator checks the 500-character description limit.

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
