"""Double-entry ledger in whole credits.

Every movement is a transfer from one account to another, so credits are never created or
destroyed by accident: the balances of all accounts always sum to zero. New credits enter
circulation from the issuance account, which is the only kind allowed to go negative.

Resident accounts earn an allowance continuously. It is not written to the database on a
timer; `balance()` adds what has accrued since the last settlement, and the accrual is
recorded as a transfer whenever the account next sends credits.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from simpo_ledger.db import transaction

ISSUANCE = "system:issuance"  # source of all allowances; its negative balance is total issued
SALES = "system:sales"  # receives payments for orders

SECONDS_PER_DAY = 86400

_SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    may_overdraw INTEGER NOT NULL DEFAULT 0,
    allowance_per_day INTEGER NOT NULL DEFAULT 0 CHECK (allowance_per_day >= 0),
    accrued_until REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS transfers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at REAL NOT NULL,
    from_account TEXT NOT NULL REFERENCES accounts(id),
    to_account TEXT NOT NULL REFERENCES accounts(id),
    amount INTEGER NOT NULL CHECK (amount > 0),
    kind TEXT NOT NULL,
    reference TEXT NOT NULL DEFAULT '',
    CHECK (from_account != to_account)
);
CREATE INDEX IF NOT EXISTS transfers_from ON transfers(from_account);
CREATE INDEX IF NOT EXISTS transfers_to ON transfers(to_account);
"""


class InsufficientFunds(Exception):
    def __init__(self, balance: int, needed: int) -> None:
        super().__init__(f"balance {balance} is less than {needed}")
        self.balance = balance
        self.needed = needed


@dataclass(frozen=True)
class Transfer:
    id: int
    created_at: float
    from_account: str
    to_account: str
    amount: int
    kind: str
    reference: str


class Ledger:
    def __init__(self, db: sqlite3.Connection, now: float) -> None:
        self._db = db
        for statement in _SCHEMA.split(";"):
            if statement.strip():
                db.execute(statement)
        for system_account in (ISSUANCE, SALES):
            db.execute(
                "INSERT OR IGNORE INTO accounts (id, may_overdraw, accrued_until) VALUES (?, ?, ?)",
                (system_account, system_account == ISSUANCE, now),
            )

    def open_account(self, account_id: str, allowance_per_day: int, now: float) -> None:
        """Create an account that earns `allowance_per_day` credits from `now` on."""
        self._db.execute(
            "INSERT INTO accounts (id, allowance_per_day, accrued_until) VALUES (?, ?, ?)",
            (account_id, allowance_per_day, now),
        )

    def balance(self, account_id: str, now: float) -> int:
        """Spendable credits, including allowance earned but not yet settled."""
        return self._settled(account_id) + self._pending(self._account(account_id), now)

    def transfer(
        self, from_account: str, to_account: str, amount: int, kind: str, reference: str, now: float
    ) -> None:
        """Move credits, or raise InsufficientFunds and change nothing."""
        if amount <= 0:
            raise ValueError("amount must be positive")
        with transaction(self._db):
            self._settle_allowance(from_account, now)
            sender = self._account(from_account)
            self._account(to_account)
            balance = self._settled(from_account)
            if balance < amount and not sender["may_overdraw"]:
                raise InsufficientFunds(balance, amount)
            self._insert(from_account, to_account, amount, kind, reference, now)

    def history(self, account_id: str, limit: int = 50) -> list[Transfer]:
        """Settled transfers in or out of an account, newest first."""
        rows = self._db.execute(
            "SELECT * FROM transfers WHERE from_account = ?1 OR to_account = ?1"
            " ORDER BY id DESC LIMIT ?2",
            (account_id, limit),
        ).fetchall()
        return [Transfer(**dict(row)) for row in rows]

    def total(self) -> int:
        """Sum of all settled balances. Always zero; exposed so tests and audits can check."""
        accounts = [row["id"] for row in self._db.execute("SELECT id FROM accounts")]
        return sum(self._settled(account) for account in accounts)

    def _account(self, account_id: str) -> sqlite3.Row:
        row = self._db.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
        if row is None:
            raise KeyError(f"no such account: {account_id}")
        return row

    def _settled(self, account_id: str) -> int:
        return self._db.execute(
            "SELECT COALESCE((SELECT SUM(amount) FROM transfers WHERE to_account = ?1), 0)"
            " - COALESCE((SELECT SUM(amount) FROM transfers WHERE from_account = ?1), 0)",
            (account_id,),
        ).fetchone()[0]

    @staticmethod
    def _pending(account: sqlite3.Row, now: float) -> int:
        elapsed = max(0.0, now - account["accrued_until"])
        return int(elapsed * account["allowance_per_day"] // SECONDS_PER_DAY)

    def _settle_allowance(self, account_id: str, now: float) -> None:
        account = self._account(account_id)
        amount = self._pending(account, now)
        if amount == 0:
            return
        # Advance only by the time the whole credits took to earn, keeping the fraction.
        earned_over = amount * SECONDS_PER_DAY / account["allowance_per_day"]
        self._db.execute(
            "UPDATE accounts SET accrued_until = accrued_until + ? WHERE id = ?",
            (earned_over, account_id),
        )
        self._insert(ISSUANCE, account_id, amount, "allowance", "", now)

    def _insert(self, from_account, to_account, amount, kind, reference, now) -> None:
        self._db.execute(
            "INSERT INTO transfers (created_at, from_account, to_account, amount, kind, reference)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (now, from_account, to_account, amount, kind, reference),
        )
