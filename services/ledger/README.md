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

## A fixed amount that goes round

`Ledger.set_pool(supply)` switches to a fixed supply: allowances are paid from a pool, spent
credits return to it, and what an empty pool cannot pay stays owed until credits come back.
It is off by default and we do not recommend it. `uv run simpo-ledger-sim` compares the two
ways over a year of invented residents, and [docs/credits.md](../../docs/credits.md) explains
the result: a pool is either too large to matter or takes meals from those who save least.

Storage is SQLite for now. Databases from before the cap and the redeemed account are
upgraded when opened.
