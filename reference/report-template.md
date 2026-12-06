# Audit report template

Write the report in the profile's story language. One report per channel at levels 1–2; one separate report for level 3. Draft it in the conversation or a local file first; publish to `audit.reports.location` only after the Product Owner approves.

```
Audit — <feature or story> — <market> — <channel or "mobile ↔ web"> — <date>
Scope: <epic/stories, sprints> · Sources read: <tracker, wiki, design, QA reviews>
Result: <N> stories · <passing>/<N> pass · mean score <x> · QA points due to stories <y %>

1. Summary (3 lines: what is wrong, what to fix first, what to decide)

2. Top causes (max 5, highest impact first)
| Cause | Check | Severity | Stories / criteria | One line |

3. Findings
| # | Check | Story / criterion | Cause | Type | Severity | Confidence | Finding (quote both sides for contradictions) | Proposed fix |

4. Decisions needed
| # | Question | Recommendation |

5. QA attribution (reference/qa-attribution.md)
| QA item | Point | Category | Check | Evidence |
Totals: story-gap · rule-not-cited · development · environment · design · out-of-story-scope · content-data · unclassified

6. Patch per story (criterion → corrected text, for the writer once the ticket is named)

7. Registry candidates
| Lesson | Applies when | Evidence | New or repeat of L-… |

8. Missing checks · Missing inputs

9. To check (low confidence)

10. Previous audit comparison (score, causes closed, causes new)
```

Rules for the report:

- Quote, do not paraphrase, the texts that contradict each other.
- A proposed fix is the corrected text, ready to paste.
- Do not edit tickets. The Product Owner names a ticket to have the writer apply a fix.
- If `ai_mentions_allowed` is false, the published report does not mention Claude or AI tools.
