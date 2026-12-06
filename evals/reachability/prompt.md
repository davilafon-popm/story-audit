Audit this draft story (market: Northwind, channel: mobile, English). Do not use any connector; everything you need is here. Plugin root: use the installed story-audit plugin.

Story ABC-101 – Transfer between own accounts – data entry
As a customer with two or more own accounts, I want to enter a transfer between my accounts, so that I can move money.

1. Destination sheet
Given the user chose a source account,
when they open the "Destination account" sheet,
then the system shows "Destination account", "Amount*", "Concept*" and the buttons "Back" and "Continue".
* "Continue" stays disabled until destination account, amount and concept are complete and without error.

2. Amount validation
Given the user is on the "Destination account" sheet,
when they enter the amount,
then the system formats it as USD, for example "$ 1,000.00".
* If the amount is empty when trying to continue, the system shows under the field "This field is required".

3. Concept validation
Given the user is on the "Destination account" sheet,
when they type the concept,
then the system accepts up to 50 characters.
* If the concept is empty when trying to continue, the system shows "This field is required".
