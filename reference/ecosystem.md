# The story ecosystem (v1)

> This file is shared, word for word, by story-forge, story-audit and story-verify (`reference/ecosystem.md` in each plugin). Each repository checks that its copy matches the others (`tools/check_shared_contracts.py`, run in CI). Change all three or none.

Three plugins that work alone and learn together:

| Member | Job | Main output |
| --- | --- | --- |
| **story-forge** (writer) | Writes stories from requirements and designs | The story, with "Previous findings applied" |
| **story-audit** (auditor) | Checks the story's text, its siblings and QA reviews | Findings, QA attribution, audit records |
| **story-verify** (verifier) | Checks the running app against each acceptance criterion | Results with evidence, defect patterns |

Any other writer, auditor or verifier can join by reading and writing the shared stores below in these formats.

## Scenarios

Install only what the scenario needs. Each member detects the others through the stores in the profile, not through installed plugins, and works the same when a store is missing.

| Scenario | Members | What flows |
| --- | --- | --- |
| Write only | forge | The writer reads the learning brief, if one exists |
| Review existing stories | audit | Findings and QA attribution; lessons for whoever writes next |
| Acceptance check of a build | verify | Results per criterion; defect patterns |
| Write and review | forge + audit | Audit lessons reach the next story |
| Review and check | audit + verify | The app's real behavior makes QA attribution sharper; verify's story defects become audit lessons |
| Write and check | forge + verify | Repeated defects become safeguards the writer adds to the next story |
| Full loop | forge + audit + verify | Everything above, through one learning brief |

## Shared stores (per market, private)

| Store | Profile key | Written by | Read by |
| --- | --- | --- | --- |
| Team profile | the profile file | the team | all |
| **Learning brief** | `markets[].learning.brief` | audit (`sa-findings`), verify (`sv-patterns`) after the Product Owner's decisions; any member on "refresh the learning brief" | **writers, first** |
| Findings registry (lessons) | `markets[].findings` | audit, verify, forge's retro — candidates only | writers (fallback), audit |
| QA ledger | `audit.qa_ledger` | audit (`sa-qa`) | audit, verify (`sv-patterns --ledger`) |
| Audit records | `audit.records.location` | audit | audit, writers (last audit of a feature) |
| Verification records | `verify.records.location` | verify | verify, audit (QA attribution) |
| Patterns registry | `verify.patterns.registry` | verify (`sv-patterns`) | verify, audit |

Formats: findings registry `reference/findings-format.md`; the others are defined by the member that writes them. Never read or write another market's stores.

## Defect taxonomy and story safeguards

One set of codes for QA points (`sa-qa`), verification results (`sv-verify`) and patterns (`sv-patterns`). The **safeguard** is the check of the catalog that, when the story meets it, prevents the defect — this is how a developer's repeated mistake becomes something the writer can prevent.

| Code | Owner | Defect | Safeguard in the story |
| --- | --- | --- | --- |
| `D-TEXT` | development | Text differs from the literal text | Q-25 literal texts |
| `D-I18N` | development | Wrong language or untranslated | Q-20 language rule and source of translated texts |
| `D-MARKET` | development | Another market's data | Q-15 market data named explicitly |
| `D-ERROR` | development | Generic or technical error instead of the specified message | Q-18 error behavior per service, Q-19 literal messages |
| `D-VALIDATION` | development | Validation missing or wrong | Q-21 formats and limits, Q-27 validation path |
| `D-STATE` | development | Element shown, hidden, enabled or disabled against the story | Q-29 out of scope, Q-08 reachability |
| `D-NAV` | development | Wrong screen or step | Q-27 coverage of alternative paths |
| `D-DATA` | development | Wrong data, order or format | Q-13 service or catalog named, Q-21 formats |
| `D-UNFINISHED` | development | Placeholder for something in scope | Q-29 scope |
| `D-CRASH` | development | Crash or freeze | — |
| `S-VAGUE` | product-owner | Vague words | Q-06, Q-19 |
| `S-NOT-OBSERVABLE` | product-owner | No observable outcome | Q-17 |
| `S-AMBIGUOUS` | product-owner | More than one reading | Q-07 |
| `S-GAP` | product-owner | Behavior not defined | Q-27, Q-18 |
| `S-SCOPE` | product-owner | Promises out-of-scope items, or omits in-scope ones | Q-29 |
| `S-DESIGN` | product-owner | Contradicts the design or uses another channel's | Q-12, Q-10 |
| `S-RULE` | product-owner | Ignores an applicable knowledge-base rule | Q-14, Q-20 |
| `E-SERVICE` | environment | Service down or failing | — |
| `E-DATA` | environment | Test data missing | — |
| `E-BUILD` | environment | Wrong build or configuration | — |

## The learning brief

The fastest way to share what the ecosystem learned: one small file per market that a writer reads in seconds, instead of opening registries, ledgers and records.

```
# Learning brief — <market> — updated <date> by <member>
Sources: findings registry (<n> approved), patterns registry (<n> confirmed), QA ledger to <date>

## Do (approved lessons)
| Code | Applies when | Do this | Why (evidence) |

## Guard (confirmed defect patterns → safeguard in the story)
| Pattern | Owner | Type | Recurring | Safeguard to write | Seen |

## Pending decisions
<n> candidate lessons · <n> candidate patterns — ask the Product Owner
```

Rules:

- At most ~40 rows; only `approved` lessons and `confirmed`, `reported` or `recurring` patterns. Candidates are counted, not listed.
- Each row is one actionable sentence for the writer, with no ticket keys or people.
- Build it with the `build_brief.py` script that story-audit and story-verify ship (identical in both), never by hand, so every member writes the same file. Regenerate it after every Product Owner decision on lessons or patterns. A writer that finds the brief older than the registry it summarizes says so once and reads the registry.

## Handoffs

| Event | Producer does | So that |
| --- | --- | --- |
| QA sends reviews or bugs | `sa-qa` records each point with category **and** defect code | verify and audit count the same thing |
| A build is verified | `sv-verify` saves a record with defect codes per criterion | audit attributes QA with real app behavior |
| Patterns are confirmed | `sv-patterns` adds candidate lessons to the findings registry: product-owner patterns as lessons, development patterns as safeguards | the writer prevents them from the first draft |
| Lessons are approved or rejected | `sa-findings` updates the registry and **regenerates the brief** | the next story uses them |
| A lesson repeats | `sa-findings` proposes a knowledge-base rule and a lint check | the lesson becomes a standard |
| A story is drafted | the writer reads the brief, applies it, and lists "Previous findings applied" | the lint can check them |

## Rules for every member

- One market per run. Only the Product Owner approves lessons, patterns and rules.
- Members add candidates; they never change a status on their own.
- No people's names, secrets, account or card numbers in any shared store.
- A member that finds a store missing keeps working and says once what it could not share.
