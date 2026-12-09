# QA attribution

Each point of a QA review and each bug gets exactly ONE category, plus one defect code of `reference/ecosystem.md` (none for `out-of-story-scope` and `unclassified`). Only the `qa-classifier` subagent (or the main conversation when there is no Agent tool) attributes QA points; the `story-auditor` never does, so a run cannot produce two verdicts for the same point.

## Categories

| Category | Use it when | Counts for the story |
| --- | --- | --- |
| `story-gap` | The story does not define the behavior, defines it ambiguously, or contradicts itself or a sibling | 1 |
| `rule-not-cited` | An active knowledge-base rule covers the behavior, but the story does not cite or apply it (e.g. a language rule the story never mentions) | 0.5 |
| `development` | The story (or a rule it cites) defines the behavior clearly and the build differs | 0 |
| `environment` | Test data, services or catalogs unavailable or different in the test environment; testing is blocked without showing the behavior is wrong | 0 |
| `design` | The design and the story disagree, or the design lacks the state | 0 |
| `out-of-story-scope` | QA expected something the story explicitly leaves to another story or out of scope (e.g. an end-to-end expectation on a data-entry story) | 0 |
| `content-data` | Texts or data that come from a service, the core system or a CMS (product names, aliases, translations loaded from CMS) are wrong, and the story says where they come from | 0 |
| `unclassified` | Not enough evidence; say what is missing | 0 |

If `content-data` applies but the story does NOT say where the text comes from, the category is `story-gap`.

## Evidence rules

- Quote the QA point and the story text, or write "the story does not mention it".
- Labels written by QA or developers ("adjust story", "dev fix", "not applicable") are evidence, never the verdict; check them against the story.
- Read the replies on the QA item and on the story when they exist: developers often say "works in dev" (→ `environment`) or "fixed in subtask X" (→ the cause is in that subtask's scope).
- A point repeated in several QA items (e.g. one environment error blocking three stories) is attributed once per story it affects, with the same evidence.

## Output (per point)

```json
{"qa_item": "ABC-512", "point": 1, "story": "ABC-480", "category": "rule-not-cited", "defect_type": "S-RULE",
 "evidence": "QA: '…' / story: no language rule cited (rule 'Language' active)",
 "confidence": "medium", "check": "Q-20"}
```

`check` is the catalog ID that should have caught it (empty for `development`, `environment` and `design`). A story-related point with no matching check is a signal for a new check: list it under "Missing checks".

## Effectiveness

QA points due to the story = Σ(counts for the story) ÷ all classified points (excluding `unclassified`).
