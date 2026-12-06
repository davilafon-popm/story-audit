Attribute the QA points (market: Northwind, channel: mobile, English). No connectors needed.

Story ABC-505 – Own transfer – data entry. Scope: from the transfer screen to the breakdown. Out of scope: executing the transfer, result and receipt (covered in ABC-506).
Criterion 8: if the amount exceeds the "Available" balance, the system shows the red banner "Insufficient funds in the source account." and keeps "Continue" disabled.

QA review ABC-960:
1. With a source account with $0.00 balance, the app shows "UNKNOWN_ERROR" instead of an insufficient-funds message.
2. With enough balance, executing the transfer fails with "UNKNOWN_ERROR"; expected to complete the end-to-end flow.
