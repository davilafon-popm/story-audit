# Audit record (v1)

Every audit run leaves one machine-readable record per story. Records make audits comparable over time, allow repeatability checks, keep the Product Owner's decisions for calibration, and let the writer read the last audit of a feature before drafting a new story of it.

## Where

`audit.records.location` in the profile: a folder (local or in a repository) with one file per story and run:

```
<records>/<market>/<STORY-KEY>/<YYYY-MM-DD>-<run>.json
```

Without a location, save the record next to the report and tell the user once that history is not being kept.

## Schema

```json
{
  "record_version": 1,
  "story": "ABC-480", "market": "main", "channel": "mobile",
  "epic": "ABC-10", "sprint": "Sprint 27",
  "run": "2026-12-05-1", "level": "story",
  "mode": "shadow",
  "story_updated": "2026-12-01T15:18:41-06:00",
  "criteria_count": 20,
  "catalog_version": 1,
  "findings": [
    {"id": "F1", "check": "Q-08", "criterion": "6,8,9", "root_cause": "RC1",
     "severity": "blocks", "confidence": "high", "type": "semantic",
     "finding": "…", "fix": "…", "decision": null}
  ],
  "qa": [
    {"qa_item": "ABC-512", "point": 1, "category": "rule-not-cited", "check": "Q-20", "confidence": "medium"}
  ],
  "score": {"value": 71, "passes": false},
  "candidates": ["lesson text …"],
  "missing_checks": ["…"]
}
```

- `epic` and `sprint` (optional, from the tracker) group records for `score.py --trend`.
- `root_cause`: findings with the same cause share an ID (three image problems caused by one copied block are one cause).
- `decision`: `accepted`, `rejected` or `null` (pending) — filled when the Product Owner reviews the audit.
- `story_updated`: the ticket's last update; a feature run skips stories whose `story_updated` did not change since their last record (incremental audit).

## Shadow mode

With `audit.mode: shadow` (recommended until the auditor is calibrated):

- Records and reports are written only to the records location and shown in the conversation.
- Nothing is written to the wiki, the findings registry or the tracker. Lesson candidates stay in the record's `candidates` until the Product Owner moves them to the registry.

## Uses

- `scripts/score.py` computes `score` from the record's findings.
- `scripts/score.py --check <files>` validates records against `reference/schemas/audit-record.schema.json` (and `scripts/schema_check.py qa-ledger <ledger>` the QA ledger); run it before scoring.
- `scripts/score.py --gates <folder>` gives the calibration gates of `reference/scoring.md`.
- `scripts/score.py --compare A.json B.json` measures repeatability between two runs of the same story.
- `scripts/score.py --summary <folder>` gives effectiveness per feature and sprint: QA points due to stories, stories passing, open blocking findings, and the share of findings the Product Owner accepted (calibration).
