# story-audit evaluation cases

Fictional cases with a known answer and no connectors. Run them before each release and after changing the catalog or the agents:

| Case | Measures |
| --- | --- |
| reachability | A message that can never appear because a button stays disabled (Q-08) |
| rule-not-cited | Language rule not cited (Q-20) and the `rule-not-cited` QA category |
| message-received | "The message received" and vague error messages (Q-19, Q-06), missing service (Q-13) |
| same-image | Same image in two criteria → widen one criterion (Q-12) |
| out-of-scope-qa | QA expectation outside the story's scope (`out-of-story-scope`) vs development |
| clean-story | Precision: a sound story passes without invented findings |

Run: `claude plugin eval story-audit@story-audit --runs 3`. Every finding the Product Owner rejects in a real audit because it was wrong becomes a new case here.
