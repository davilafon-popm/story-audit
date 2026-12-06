---
type: llm
weight: 1
---

The audit reports, with check Q-08 (reachability) or Q-07 and severity "blocks", that the "This field is required" messages of criteria 2 and 3 can never appear because "Continue" is disabled until the fields are complete (criterion 1). The fix says when the message appears instead (for example, when the user leaves the field empty). It also flags that the amount format lacks decimals/maximum (Q-21) or the vague "for example" (Q-06). It does not attribute QA points (there are none) and computes or asks for the score with scripts/score.py.