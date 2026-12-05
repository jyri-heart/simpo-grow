"""Ordering food with meal credits.

Placing an order reserves stock and redeems credits in one database transaction, so a
resident is never charged for food that is not reserved, and stock is never reserved unpaid.

Credits are a way of sharing out the food there is, not money: they cannot be bought, sold
or passed on, a balance stops growing once it holds a few days' allowance, and spent credits
are redeemed out of circulation.
"""

from __future__ import annotations

import hashlib
import secrets
import sqlite3
import uuid
from dataclasses import dataclass

from simpo_ledger import InsufficientFunds, Ledger
from simpo_ledger.db import transaction

DAILY_ALLOWANCE = 100  # credits every resident earns per day, unless changed by set_allowance
BALANCE_CAP_DAYS = 3  # a balance stops growing once it holds this many days of allowance
MAX_QUANTITY = 20  # per menu item in one order

PLACED, PREPARING, OUT_FOR_DELIVERY, DELIVERED, CANCELLED = (
    "placed",
    "preparing",
    "out_for_delivery",
    "delivered",
    "cancelled",
)
_NEXT_STATUS = {PLACED: PREPARING, PREPARING: OUT_FOR_DELIVERY, OUT_FOR_DELIVERY: DELIVERED}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS residents (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    token_hash TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS menu_items (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    price INTEGER NOT NULL CHECK (price > 0),
    available INTEGER NOT NULL CHECK (available >= 0)
);
CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY,
    resident_id TEXT NOT NULL REFERENCES residents(id),
    status TEXT NOT NULL,
    total INTEGER NOT NULL,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    idempotency_key TEXT NOT NULL,
    UNIQUE (resident_id, idempotency_key)
);
CREATE TABLE IF NOT EXISTS order_lines (
    order_id TEXT NOT NULL REFERENCES orders(id),
    item_id TEXT NOT NULL REFERENCES menu_items(id),
    name TEXT NOT NULL,
    unit_price INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (order_id, item_id)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS supply_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    at REAL NOT NULL,
    item_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('stockout', 'waste')),
    quantity INTEGER NOT NULL CHECK (quantity > 0)
)
"""


class OrderError(Exception):
    """An order request that cannot be fulfilled; the message is safe to show the resident."""


class OutOfStock(OrderError):
    def __init__(self, item_id: str, name: str, available: int, wanted: int) -> None:
        super().__init__(f"Only {available} of {name} left.")
        self.item_id = item_id
        self.short = wanted - available


@dataclass(frozen=True)
class Resident:
    id: str
    name: str
    address: str

    @property
    def account(self) -> str:
        return f"resident:{self.id}"


@dataclass(frozen=True)
class MenuItem:
    id: str
    name: str
    description: str
    price: int
    available: int


@dataclass(frozen=True)
class OrderLine:
    item_id: str
    name: str
    unit_price: int
    quantity: int


@dataclass(frozen=True)
class Order:
    id: str
    resident_id: str
    status: str
    total: int
    created_at: float
    updated_at: float
    lines: tuple[OrderLine, ...]


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class Shop:
    def __init__(self, db: sqlite3.Connection, ledger: Ledger) -> None:
        self._db = db
        self.ledger = ledger
        for statement in _SCHEMA.split(";"):
            db.execute(statement)
        ledger.cap_uncapped_accounts(BALANCE_CAP_DAYS)

    # ---- allowance

    def allowance(self) -> int:
        """Credits a resident earns per day."""
        row = self._db.execute("SELECT value FROM settings WHERE key = 'allowance'").fetchone()
        return int(row["value"]) if row else DAILY_ALLOWANCE

    def set_allowance(self, per_day: int, now: float) -> None:
        """Change the daily allowance of every resident from `now` on. Balances are kept."""
        if per_day <= 0:
            raise ValueError("the allowance must be positive")
        with transaction(self._db):
            self._db.execute(
                "INSERT INTO settings (key, value) VALUES ('allowance', ?)"
                " ON CONFLICT (key) DO UPDATE SET value = excluded.value",
                (str(per_day),),
            )
            for row in self._db.execute("SELECT id FROM residents").fetchall():
                self.ledger.set_allowance(
                    f"resident:{row['id']}", per_day, per_day * BALANCE_CAP_DAYS, now
                )

    # ---- residents

    def register_resident(self, name: str, address: str, now: float) -> tuple[Resident, str]:
        """Create a resident whose balance starts earning the allowance at `now`.

        Returns the resident and their access token. Only a hash of the token is stored, so
        this is the one chance to hand it over.
        """
        resident = Resident(uuid.uuid4().hex, name, address)
        token = secrets.token_urlsafe(32)
        with transaction(self._db):
            self._db.execute(
                "INSERT INTO residents (id, name, address, token_hash) VALUES (?, ?, ?, ?)",
                (resident.id, name, address, _hash(token)),
            )
            per_day = self.allowance()
            self.ledger.open_account(
                resident.account, per_day, now, balance_cap=per_day * BALANCE_CAP_DAYS
            )
        return resident, token

    def resident_by_token(self, token: str) -> Resident | None:
        row = self._db.execute(
            "SELECT id, name, address FROM residents WHERE token_hash = ?", (_hash(token),)
        ).fetchone()
        return Resident(**dict(row)) if row else None

    # ---- menu

    def set_menu_item(self, item: MenuItem) -> None:
        """Add a menu item or replace its details and stock."""
        self._db.execute(
            "INSERT INTO menu_items (id, name, description, price, available)"
            " VALUES (:id, :name, :description, :price, :available)"
            " ON CONFLICT (id) DO UPDATE SET name = :name, description = :description,"
            " price = :price, available = :available",
            item.__dict__,
        )

    def menu(self) -> list[MenuItem]:
        rows = self._db.execute("SELECT * FROM menu_items ORDER BY name").fetchall()
        return [MenuItem(**dict(row)) for row in rows]

    # ---- orders

    def place_order(
        self, resident: Resident, quantities: dict[str, int], idempotency_key: str, now: float
    ) -> Order:
        """Reserve stock and redeem credits, or raise OrderError and change nothing.

        Repeating a request with the same idempotency key returns the original order instead
        of charging again, so clients can safely retry after a lost response. An order refused
        for lack of stock is noted, so that demand the kitchen could not meet can be measured.
        """
        try:
            return self._place_order(resident, quantities, idempotency_key, now)
        except OutOfStock as shortage:
            # Recorded after the failed order has been rolled back, so the note survives it.
            self._record("stockout", shortage.item_id, shortage.short, now)
            raise

    def _place_order(
        self, resident: Resident, quantities: dict[str, int], idempotency_key: str, now: float
    ) -> Order:
        if not quantities:
            raise OrderError("The order is empty.")
        if any(not 1 <= quantity <= MAX_QUANTITY for quantity in quantities.values()):
            raise OrderError(f"Quantities must be between 1 and {MAX_QUANTITY}.")
        with transaction(self._db):
            existing = self._db.execute(
                "SELECT id FROM orders WHERE resident_id = ? AND idempotency_key = ?",
                (resident.id, idempotency_key),
            ).fetchone()
            if existing:
                return self._order(existing["id"])

            order_id = uuid.uuid4().hex
            lines = []
            for item_id, quantity in sorted(quantities.items()):
                item = self._db.execute(
                    "SELECT * FROM menu_items WHERE id = ?", (item_id,)
                ).fetchone()
                if item is None:
                    raise OrderError("An item in the order is no longer on the menu.")
                if item["available"] < quantity:
                    raise OutOfStock(item_id, item["name"], item["available"], quantity)
                self._db.execute(
                    "UPDATE menu_items SET available = available - ? WHERE id = ?",
                    (quantity, item_id),
                )
                lines.append(OrderLine(item_id, item["name"], item["price"], quantity))
            total = sum(line.unit_price * line.quantity for line in lines)

            self._db.execute(
                "INSERT INTO orders (id, resident_id, status, total, created_at, updated_at,"
                " idempotency_key) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (order_id, resident.id, PLACED, total, now, now, idempotency_key),
            )
            self._db.executemany(
                "INSERT INTO order_lines (order_id, item_id, name, unit_price, quantity)"
                " VALUES (?, ?, ?, ?, ?)",
                [(order_id, *line.__dict__.values()) for line in lines],
            )
            try:
                self.ledger.transfer(
                    resident.account, self.ledger.spent_account, total, "order", order_id, now
                )
            except InsufficientFunds as exc:
                raise OrderError(
                    f"This order costs {total} credits and you have {exc.balance}."
                ) from exc
            return self._order(order_id)

    def cancel_order(self, resident: Resident, order_id: str, now: float) -> Order:
        """Cancel an order that the kitchen has not started, refunding and restocking it."""
        with transaction(self._db):
            order = self._owned(resident, order_id)
            if order.status != PLACED:
                raise OrderError("This order can no longer be cancelled.")
            self._set_status(order_id, CANCELLED, now)
            for line in order.lines:
                self._db.execute(
                    "UPDATE menu_items SET available = available + ? WHERE id = ?",
                    (line.quantity, line.item_id),
                )
            self.ledger.transfer(
                self.ledger.spent_account, resident.account, order.total, "refund", order_id, now
            )
            return self._order(order_id)

    def advance_order(self, order_id: str, now: float) -> Order:
        """Move an order to its next stage: preparing, out for delivery, delivered."""
        with transaction(self._db):
            order = self._order(order_id)
            if order.status not in _NEXT_STATUS:
                raise OrderError(f"A {order.status} order cannot be advanced.")
            self._set_status(order_id, _NEXT_STATUS[order.status], now)
            return self._order(order_id)

    def orders_for(self, resident: Resident, limit: int = 20) -> list[Order]:
        """A resident's orders, newest first."""
        rows = self._db.execute(
            "SELECT id FROM orders WHERE resident_id = ? ORDER BY created_at DESC, id LIMIT ?",
            (resident.id, limit),
        ).fetchall()
        return [self._order(row["id"]) for row in rows]

    def open_orders(self) -> list[Order]:
        """Orders still to be prepared or delivered, oldest first."""
        rows = self._db.execute(
            "SELECT id FROM orders WHERE status IN (?, ?, ?) ORDER BY created_at, id",
            tuple(_NEXT_STATUS),
        ).fetchall()
        return [self._order(row["id"]) for row in rows]

    # ---- supply and demand

    def write_off(self, item_id: str, quantity: int, now: float) -> MenuItem:
        """Remove unsold portions from stock and count them as waste."""
        if quantity <= 0:
            raise OrderError("The quantity must be positive.")
        with transaction(self._db):
            item = self._db.execute("SELECT * FROM menu_items WHERE id = ?", (item_id,)).fetchone()
            if item is None:
                raise KeyError(f"no such menu item: {item_id}")
            if item["available"] < quantity:
                raise OrderError(f"Only {item['available']} of {item['name']} in stock.")
            self._db.execute(
                "UPDATE menu_items SET available = available - ? WHERE id = ?", (quantity, item_id)
            )
            self._record("waste", item_id, quantity, now)
            row = self._db.execute("SELECT * FROM menu_items WHERE id = ?", (item_id,)).fetchone()
            return MenuItem(**dict(row))

    def metrics(self, since: float, now: float) -> dict:
        """How well supply, demand and credits matched between `since` and `now`.

        Waste means the allowance or the menu could be more generous; refused orders and
        many full balances mean residents hold more credits than there is food to redeem.
        """
        served = self._db.execute(
            "SELECT COALESCE(SUM(l.quantity), 0) FROM order_lines l JOIN orders o ON o.id ="
            " l.order_id WHERE o.status != ? AND o.created_at >= ? AND o.created_at <= ?",
            (CANCELLED, since, now),
        ).fetchone()[0]
        events = {
            kind: self._db.execute(
                "SELECT COUNT(*), COALESCE(SUM(quantity), 0) FROM supply_events"
                " WHERE kind = ? AND at >= ? AND at <= ?",
                (kind, since, now),
            ).fetchone()
            for kind in ("waste", "stockout")
        }
        wasted = events["waste"][1]
        refused, short = events["stockout"]
        accounts = [f"resident:{row['id']}" for row in self._db.execute("SELECT id FROM residents")]
        full = sum(
            1
            for account in accounts
            if (cap := self.ledger.balance_cap(account)) is not None
            and self.ledger.balance(account, now) >= cap
        )
        return {
            "portions_served": served,
            "portions_wasted": wasted,
            "waste_share": wasted / (served + wasted) if served + wasted else 0.0,
            "orders_refused_for_stock": refused,
            "portions_short": short,
            "shortage_share": short / (served + short) if served + short else 0.0,
            "residents": len(accounts),
            "residents_with_full_balance": full,
            "allowance_per_day": self.allowance(),
            "credits": self.ledger.supply(),
        }

    def _record(self, kind: str, item_id: str, quantity: int, now: float) -> None:
        self._db.execute(
            "INSERT INTO supply_events (at, item_id, kind, quantity) VALUES (?, ?, ?, ?)",
            (now, item_id, kind, quantity),
        )

    def _owned(self, resident: Resident, order_id: str) -> Order:
        row = self._db.execute(
            "SELECT 1 FROM orders WHERE id = ? AND resident_id = ?", (order_id, resident.id)
        ).fetchone()
        if row is None:
            raise KeyError(f"no such order: {order_id}")
        return self._order(order_id)

    def _order(self, order_id: str) -> Order:
        row = self._db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        if row is None:
            raise KeyError(f"no such order: {order_id}")
        lines = self._db.execute(
            "SELECT item_id, name, unit_price, quantity FROM order_lines"
            " WHERE order_id = ? ORDER BY name",
            (order_id,),
        ).fetchall()
        fields = {key: row[key] for key in row.keys() if key != "idempotency_key"}
        return Order(**fields, lines=tuple(OrderLine(**dict(line)) for line in lines))

    def _set_status(self, order_id: str, status: str, now: float) -> None:
        self._db.execute(
            "UPDATE orders SET status = ?, updated_at = ? WHERE id = ?", (status, now, order_id)
        )
