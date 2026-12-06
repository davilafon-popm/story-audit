Audit this story (market: Northwind, channel: mobile, English). No connectors needed. Knowledge-base rules: none apply. Services inventory: "Accounts query".

Story ABC-606 – Accounts list
As a customer with at least one account, I want to see my accounts, so that I know my balances.
1. Show accounts
Given the user is signed in,
when they open "My accounts",
then the system shows each account from the Accounts query service with its alias, masked number "•••• 1234" and available balance in USD with two decimals.
Visual reference: image 01-accounts.png
2. No accounts
Given the Accounts query service returns no accounts,
when the user opens "My accounts",
then the system shows "You have no accounts yet."
Visual reference: image 02-empty.png
3. Service error
Given the user is signed in,
when the Accounts query service fails or does not answer within 10 seconds,
then the system shows "We could not load your accounts. Try again." and the button "Try again", which repeats the query.
Visual reference: image 03-error.png
