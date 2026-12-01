# Ledger

The residents' virtual currency (`simpo_ledger`), kept as a double-entry ledger in whole credits.

- Every movement is a transfer between two accounts, so the balances of all accounts always
  sum to zero.
- Resident accounts earn an allowance continuously. Reading a balance includes what has
  accrued; the accrual is written as a transfer the next time the account spends.
- Resident accounts cannot go below zero. New credits come from the issuance account, whose
  negative balance is the total ever issued.

Storage is SQLite for now.
