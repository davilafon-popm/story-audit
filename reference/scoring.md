# Scoring, repeatability and effectiveness

The model finds and explains; numbers come from `scripts/score.py` (plugin-root path), so they are repeatable. Run it with `python -I`. Input: audit records (`reference/audit-record.md`).

## Story score (v2)

1. Ignore findings with `confidence: low` (they go to "To check") and findings the Product Owner rejected.
2. Group the rest by `root_cause`; each cause counts once, with the highest severity among its findings.
3. `penalty = Σ weight(severity)` over causes — weights from `audit.weights` (default blocks 25 · fix 8 · suggestion 2).
4. `score = max(0, round(100 − 10 × penalty ÷ max(criteria, 5)))` — the penalty is spread over the story's size, so a long, mostly sound story is not scored like a broken short one.
5. The story **passes** only if no blocking cause remains, whatever the score.

Examples: 20 criteria and one `fix` → 96. Five criteria and one `blocks` → 50 (and does not pass).

## Repeatability

`score.py --compare A.json B.json` (two runs of the same story) returns:

- `blocking_agreement` — overlap of blocking findings, matched by check ID and criteria (Jaccard).
- `all_findings_agreement` — the same for every counted finding.
- `qa_agreement` — share of QA points with the same category in both runs, and the disagreements.

Readiness gate: blocking agreement ≥ 0.9 and QA agreement ≥ 0.9 on five stories run twice.

## Effectiveness

`score.py --summary <records folder>` uses the latest record of each story:

| Measure | Meaning |
| --- | --- |
| `passing` / `stories` | Stories without blocking causes |
| `mean_score` | Mean story score |
| `qa_due_to_stories` | Σ weights of QA points (`story-gap` 1, `rule-not-cited` 0.5) ÷ classified QA points (`reference/qa-attribution.md`) |
| `open_blocking` | Blocking causes still open |
| `acceptance_rate` | Findings the Product Owner accepted ÷ findings decided — the auditor's precision |

The loop works when `qa_due_to_stories` falls sprint after sprint and `acceptance_rate` stays high.

`score.py --trend <records folder> [--by sprint|epic] [--html trend.html]` gives the same measures per sprint or epic (records carry the optional `sprint` and `epic` fields) and, with `--html`, a self-contained page with the chart of mean score and share of QA points due to stories. Publish it to the wiki only in active mode.

## Calibration

The Product Owner's accept/reject decisions live in the records (`decision`).

`score.py --gates <records folder>` decides when `audit.mode` can go from `shadow` to `active`. All three gates must pass, with at least 3 stories audited twice and 10 decided findings:

| Gate | Minimum | Measured on |
| --- | --- | --- |
| repeatability | 0.90 | mean blocking agreement between the last two runs of each story |
| blocking_acceptance | 0.80 | accepted share of decided blocking findings (latest record per story) |
| other_acceptance | 0.70 | accepted share of other decided findings |

`ready_for_active: true` is a recommendation; the Product Owner changes the mode. A rejected finding that was clearly wrong becomes a case in `evals/` (story text + expected result) so later versions do not repeat it.
