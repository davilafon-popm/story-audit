# story-audit

[Español](README.es.md) · License: [Apache 2.0](LICENSE) · Status: early release (0.3.0) · Companion: [story-forge](https://github.com/davilafon-popm/story-forge)

Audits the precision and effectiveness of user stories, and feeds what it learns back into the next stories.

| Level | Skill | What it checks |
| --- | --- | --- |
| Entry point | `sa-audit` | Picks the level and scope, runs it, scores, drafts the report |
| 1 · Story | `sa-story` | Contradictions inside the story, channel purity, traceability, testability, vague words, applicable lessons |
| 2 · Feature in one channel | `sa-feature` | Gaps, overlaps, shared elements described differently, scope moved or lost between sprints, QA findings caused by stories |
| 3 · Across channels | `sa-channels` | Same business rules in mobile and web; contradiction vs accepted channel difference |
| QA intake | `sa-qa` | Every QA point in a ledger, attributed to one cause, with the stories to re-audit |
| Learning loop | `sa-findings` | Findings registry: candidates, approval, promotion to rules and catalog checks, retirement, effectiveness trend |

Subagents: `audit-collector` (Haiku), `story-auditor` (Opus; Sonnet for level-1 batches; fresh context, never attributes QA), `qa-classifier` (Haiku; the only place QA is attributed). Every subagent receives an audit package (`reference/audit-package.md`), never just a ticket key.

## Install

Claude Code:

```
/plugin marketplace add davilafon-popm/story-audit
/plugin install story-audit@story-audit
```

It is also listed in the [story-forge](https://github.com/davilafon-popm/story-forge) marketplace (`/plugin install story-audit@story-forge`), which installs it from this repository.

Claude desktop or Cowork: download this repository as a zip, rename it `story-audit.plugin` and add it as a plugin. Then say "audit story ABC-123" or "what did QA send?".

Your team profile (sites, projects, channels, QA conventions) stays private in your working folder: copy `templates/profile.audit.template.yaml`, or reuse story-forge's profile. Never commit it here.

## Check catalog

All checks have stable IDs (`reference/check-catalog.md`, Q-01 to Q-41) with the moment they apply (draft, published, feature, channels), a default severity and a type. [story-forge](https://github.com/davilafon-popm/story-forge) carries an identical copy, so its lint runs the "draft" checks with the same IDs; `tools/check_shared_contracts.py` keeps the two repositories in step.

## Shadow mode

`audit.mode: shadow` (the default until the auditor is calibrated) writes only audit records and reports; nothing goes to the wiki, the registry or the tracker. Readiness gates: repeatability ≥ 0.9 on five stories run twice, and the Product Owner accepts ≥ 80 % of blocking findings.

## How it learns

Audits, sprint retros and your own corrections add **candidate** lessons to a findings registry per market (`reference/findings-format.md`). You approve them. The story writer reads the approved lessons that apply before drafting, and the lint checks they were handled. A lesson seen three times is proposed as a rule of your knowledge base.

## Part of the story ecosystem

story-audit is one of three plugins that work alone and learn together — [story-forge](https://github.com/davilafon-popm/story-forge) writes, story-audit reviews, [story-verify](https://github.com/davilafon-popm/story-verify) checks the running app. Install only what your scenario needs. They share one profile, one defect taxonomy (every QA point gets a defect code), the findings registry and a small **learning brief** per market that the writer reads first. Details: [reference/ecosystem.md](reference/ecosystem.md).

## Works alone or with story-forge

- **Alone:** copy `templates/profile.audit.template.yaml` to your working folder and fill it in.
- **With story-forge (0.4.0 or later):** both read the same `story-forge.profile.yaml` and the same findings registry. story-forge's writer and lint use the approved lessons; its retro adds candidates.
- **With your own writer:** point it to the registry format; any writer that reads approved lessons closes the loop.

See [docs/integration.md](docs/integration.md).

## Scoring

The score is a fixed formula, not a model opinion: findings grouped by root cause, weighted by severity (blocks 25, fix 8, suggestion 2) and spread over the story's size: `100 − 10 × penalty ÷ max(criteria, 5)`; any blocking cause fails the story. `scripts/score.py` also compares two runs (repeatability) and summarizes effectiveness over audit records. Details in `reference/scoring.md`.

## Not in scope

It does not test the running product (QA does) and never edits tickets. Fixes are applied by the story writer when you name a ticket.

## Ideas adapted from open source

Lesson lifecycle with "applies when" and promotion ([prd-agents-framework](https://github.com/vshidlovsky/prd-agents-framework)), curated inbox ([claude-lessons](https://github.com/othmarodev/claude-lessons)), severity-weighted score with confidence ([us-quality-gate](https://github.com/hunterr198/us-quality-gate)), reviewer isolated from the writer ([reqlite](https://github.com/major-solutions/reqlite)), judge calibration and failures as regression cases ([reforge-ai-evals](https://github.com/Calibre-Labs/reforge-ai-evals)), scenario rules ([gherkin-lint](https://github.com/gherkin-lint/gherkin-lint)), defect taxonomy ([AQUSA](https://github.com/gglucass/AQUSA)), vague-word lists ([NALABS](https://github.com/eduardenoiu/NALABS)). Patterns only; no code was copied.

## Repository

```
.claude-plugin/   plugin and marketplace manifests (the plugin is the repository root)
skills/           sa-audit, sa-story, sa-feature, sa-channels, sa-qa, sa-findings
agents/           audit-collector, story-auditor, qa-classifier
reference/        check catalog, QA attribution, audit package and record, scoring, profile, report
scripts/score.py  score, --compare (repeatability), --summary (effectiveness), --gates (calibration), --check (schema), --trend (per sprint or epic, with a chart page)
scripts/schema_check.py  validates records and the QA ledger against reference/schemas (shared with story-verify)
scripts/build_brief.py  builds the learning brief from the registries (shared with story-verify)
templates/        minimal profile and findings registry
evals/            evaluation cases (claude plugin eval story-audit@story-audit)
tools/, tests/    validation, shared-contract check, sensitive-data scan, tests (CI: validate)
```

License: Apache 2.0. Author: David Dávila.
