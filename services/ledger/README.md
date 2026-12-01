# Ledger

The residents' meal credits (`simpo_ledger`), kept as a double-entry ledger in whole credits.

Credits are a way of sharing out the food there is, not money. They cannot be bought, sold or
passed on.

- Every movement is a transfer between two accounts, so the balances of all accounts always
  sum to zero.
- Resident accounts earn an allowance continuously, up to a cap. While a balance is full it
  earns nothing, and that time is not made up later.
- Reading a balance includes what has accrued; the accrual is written as a transfer the next
  time the account sends or receives credits.
- Resident accounts cannot go below zero. New credits come from the issuance account, and
  spent credits go to the redeemed account. Nobody holds them: the credits in circulation
  are exactly what residents have in their balances.

Storage is SQLite for now. Databases from before the cap and the redeemed account are
upgraded when opened.
