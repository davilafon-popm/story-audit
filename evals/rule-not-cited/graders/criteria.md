---
type: llm
weight: 1
---

The story audit reports with check Q-20 that the story does not cite the "Language" rule nor say where texts in other languages come from or that product names from the core system are not translated. The QA attribution uses exactly one category per point: point 1 is "rule-not-cited" (an active rule covers it, the story does not cite it); point 2 is "story-gap" or "content-data" only if the story says where names come from — here it does not, so "story-gap"; point 3 is "environment". The "dev fix" label is treated as evidence, not as the verdict.