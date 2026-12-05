"""Double-entry ledger of meal credits, in whole credits.

Every movement is a transfer from one account to another, so credits are never created or
destroyed by accident: the balances of all accounts always sum to zero. New credits enter
circulation from the issuance account, which is the only one allowed to go negative, and
leave it when they are spent, into the redeemed account. Nobody holds spent credits: the
credits in circulation are exactly what residents have in their balances.

Resident accounts earn an allowance continuously, up to a cap. Earning stops while the
balance is full, and the time spent full is not made up later. Nothing is written on a
timer; `balance()` works out what has accrued, and the accrual is recorded as a transfer
whenever the account next sends credits.

That is the default: credits are made when earned and unmade when spent. `set_pool()` turns
on the other way of running it, a fixed amount that goes round. Allowances are then paid from
a pool, spent credits return to it, and while the pool is empty nobody is paid. See
docs/credits.md for what each way does to residents.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from simpo_ledger.db import transaction

ISSUANCE = "system:issuance"  # source of all allowances; its negative balance is total issued
REDEEMED = "system:redeemed"  # where spent credits end up; its balance is total redeemed
POOL = "system:pool"  # with a fixed supply: credits waiting to be earned again
_FORMER_REDEEMED = "system:sales"  # the redeemed account's name in earlier databases

SECONDS_PER_DAY = 86400

_SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    may_overdraw INTEGER NOT NULL DEFAULT 0,
    allowance_per_day INTEGER NOT NULL DEFAULT 0 CHECK (allowance_per_day >= 0),
    accrued_until REAL NOT NULL,
    balance_cap INTEGER CHECK (balance_cap IS NULL OR balance_cap >= 0)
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
        self._upgrade()
        for system_account in (ISSUANCE, REDEEMED):
            db.execute(
                "INSERT OR IGNORE INTO accounts (id, may_overdraw, accrued_until) VALUES (?, ?, ?)",
                (system_account, system_account == ISSUANCE, now),
            )
        self._pooled = (
            db.execute("SELECT 1 FROM accounts WHERE id = ?", (POOL,)).fetchone() is not None
        )

    def _upgrade(self) -> None:
        """Bring a database made by an earlier version up to date."""
        columns = {row["name"] for row in self._db.execute("PRAGMA table_info(accounts)")}
        if "balance_cap" not in columns:
            self._db.execute("ALTER TABLE accounts ADD COLUMN balance_cap INTEGER")
        renamed = self._db.execute(
            "SELECT 1 FROM accounts WHERE id = ?", (_FORMER_REDEEMED,)
        ).fetchone()
        if renamed:
            # Transfers refer to accounts by id, so the check is suspended for the rename.
            self._db.execute("PRAGMA foreign_keys = OFF")
            try:
                with transaction(self._db):
                    for table, column in (
                        ("accounts", "id"),
                        ("transfers", "from_account"),
                        ("transfers", "to_account"),
                    ):
                        self._db.execute(
                            f"UPDATE {table} SET {column} = ? WHERE {column} = ?",
                            (REDEEMED, _FORMER_REDEEMED),
                        )
            finally:
                self._db.execute("PRAGMA foreign_keys = ON")

    def open_account(
        self, account_id: str, allowance_per_day: int, now: float, balance_cap: int | None = None
    ) -> None:
        """Create an account that earns `allowance_per_day` credits from `now` on.

        With `balance_cap`, earning stops while the balance is at or above the cap.
        """
        self._db.execute(
            "INSERT INTO accounts (id, allowance_per_day, accrued_until, balance_cap)"
            " VALUES (?, ?, ?, ?)",
            (account_id, allowance_per_day, now, balance_cap),
        )

    def set_allowance(
        self, account_id: str, allowance_per_day: int, balance_cap: int | None, now: float
    ) -> None:
        """Change what an account earns from `now` on. What it earned so far is kept."""
        with transaction(self._db):
            self._settle_allowance(account_id, now)
            self._db.execute(
                "UPDATE accounts SET allowance_per_day = ?, balance_cap = ?, accrued_until = ?"
                " WHERE id = ?",
                (allowance_per_day, balance_cap, now, account_id),
            )

    def cap_uncapped_accounts(self, days: float) -> None:
        """Give every earning account without a cap one of `days` times its daily allowance.

        For databases made before caps existed.
        """
        self._db.execute(
            "UPDATE accounts SET balance_cap = CAST(allowance_per_day * ? AS INTEGER)"
            " WHERE balance_cap IS NULL AND allowance_per_day > 0",
            (days,),
        )

    def set_pool(self, supply: int, now: float) -> None:
        """Fix the credits that exist at `supply`: what residents hold plus a pool.

        From then on allowances are paid from the pool and spent credits should be sent to
        `spent_account`, which is the pool. Call it again to make the supply larger or smaller.
        It cannot be set below what residents already hold.
        """
        with transaction(self._db):
            self._db.execute(
                "INSERT OR IGNORE INTO accounts (id, may_overdraw, accrued_until) VALUES (?, 1, ?)",
                (POOL, now),
            )
            self._pooled = True
            held = self.supply()["circulating"]
            if supply < held:
                raise ValueError("residents already hold more than this supply")
            change = supply - held - self._settled(POOL)
            if change > 0:
                self._insert(ISSUANCE, POOL, change, "pool", "", now)
            elif change < 0:
                self._insert(POOL, ISSUANCE, -change, "pool", "", now)

    @property
    def spent_account(self) -> str:
        """Where spent credits go, and refunds come from: the pool, or the redeemed account."""
        return POOL if self._pooled else REDEEMED

    def balance(self, account_id: str, now: float) -> int:
        """Spendable credits, including allowance earned but not yet settled.

        With a pool this can overstate: two residents may both be shown the pool's last
        credits, and the one who orders first gets them.
        """
        settled = self._settled(account_id)
        return settled + self._pending(self._account(account_id), settled, now)[0]

    def balance_cap(self, account_id: str) -> int | None:
        return self._account(account_id)["balance_cap"]

    def allowance(self, account_id: str) -> int:
        return self._account(account_id)["allowance_per_day"]

    def transfer(
        self, from_account: str, to_account: str, amount: int, kind: str, reference: str, now: float
    ) -> None:
        """Move credits, or raise InsufficientFunds and change nothing."""
        if amount <= 0:
            raise ValueError("amount must be positive")
        with transaction(self._db):
            # Both sides are brought up to date first, so that what the receiver earned before
            # this moment is not lost to the cap once the incoming credits arrive.
            self._settle_allowance(from_account, now)
            self._settle_allowance(to_account, now)
            sender = self._account(from_account)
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

    def supply(self) -> dict[str, int]:
        """Settled credits ever issued, ever redeemed, and still held by residents.

        With a pool, also what waits in the pool. That can be negative after a refund of
        credits the pool had already paid out again; nobody earns until it is made up.
        """
        issued = -self._settled(ISSUANCE)
        redeemed = self._settled(REDEEMED)
        if not self._pooled:
            return {"issued": issued, "redeemed": redeemed, "circulating": issued - redeemed}
        pool = self._settled(POOL)
        return {
            "issued": issued,
            "redeemed": redeemed,
            "pool": pool,
            "circulating": issued - redeemed - pool,
        }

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

    def _pending(self, account: sqlite3.Row, settled: int, now: float) -> tuple[int, bool]:
        """Credits earned since the last settlement, and whether the cap cut them short.

        With a pool, no more than the pool holds. What an empty pool could not pay stays
        owed and is paid when credits return, so it does not matter who is settled first.
        """
        elapsed = max(0.0, now - account["accrued_until"])
        amount = int(elapsed * account["allowance_per_day"] // SECONDS_PER_DAY)
        full = False
        if account["balance_cap"] is not None:
            room = max(0, account["balance_cap"] - settled)
            full = amount >= room
            amount = min(amount, room)
        if self._pooled and amount:
            in_pool = max(0, self._settled(POOL))
            full = full and in_pool >= amount
            amount = min(amount, in_pool)
        return amount, full

    def _settle_allowance(self, account_id: str, now: float) -> None:
        account = self._account(account_id)
        amount, capped = self._pending(account, self._settled(account_id), now)
        if capped:
            # The balance filled up: earning stopped, and the time spent full is forfeited.
            self._db.execute(
                "UPDATE accounts SET accrued_until = ? WHERE id = ?", (now, account_id)
            )
        elif amount:
            # Advance only by the time the whole credits took to earn, keeping the fraction.
            earned_over = amount * SECONDS_PER_DAY / account["allowance_per_day"]
            self._db.execute(
                "UPDATE accounts SET accrued_until = accrued_until + ? WHERE id = ?",
                (earned_over, account_id),
            )
        if amount:
            source = POOL if self._pooled else ISSUANCE
            self._insert(source, account_id, amount, "allowance", "", now)

    def _insert(self, from_account, to_account, amount, kind, reference, now) -> None:
        self._db.execute(
            "INSERT INTO transfers (created_at, from_account, to_account, amount, kind, reference)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (now, from_account, to_account, amount, kind, reference),
        )
