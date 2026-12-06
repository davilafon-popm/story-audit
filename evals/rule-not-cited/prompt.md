Audit this story and attribute the QA review below (market: Northwind, channel: mobile, English). No connectors needed.

Knowledge-base rules of the market (active):
- "Language": all texts, messages and states respect the language the user selected.

Story ABC-202 – Own transfer – source account
1. Source account sheet
Given the user is on "Own transfer",
when they tap "Source account",
then the system shows "Source account" with cards showing the product name or alias, account number and balance.

QA review ABC-950 (label: "dev fix"):
1. With the app in Spanish, the title "Source account" stays in English.
2. With the app in Spanish, product names appear in English.
3. The list of banks is empty in the test environment; in development it shows (developer reply: "works in dev").
