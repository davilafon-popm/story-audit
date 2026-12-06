Audit this story (market: Northwind, channel: web, English). No connectors needed.

Story ABC-303 – Pay a bill – validation
1. Validation rejected
Given the user entered the bill reference and amount,
when they click "Continue" and the validation is rejected,
then the system shows the message received and does not continue.
2. Service error
Given the user clicked "Continue",
when the validation service fails,
then the system shows an appropriate error.
