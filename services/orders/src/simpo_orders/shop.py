"""Ordering food with wallet credits.

Placing an order reserves stock and charges the wallet in one database transaction, so a
resident is never charged for food that is not reserved, and stock is never reserved unpaid.
"""

from __future__ import annotations

import hashlib
import secrets
import sqlite3
import uuid
from dataclasses import dataclass

from simpo_ledger import SALES, InsufficientFunds, Ledger
from simpo_ledger.db import transaction

DAILY_ALLOWANCE = 100  # credits every resident earns per day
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
) WITHOUT ROWID
"""


class OrderError(Exception):
    """An order request that cannot be fulfilled; the message is safe to show the resident."""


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

    # ---- residents

    def register_resident(self, name: str, address: str, now: float) -> tuple[Resident, str]:
        """Create a resident with a wallet that starts earning the allowance at `now`.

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
            self.ledger.open_account(resident.account, DAILY_ALLOWANCE, now)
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
        """Reserve stock and charge the wallet, or raise OrderError and change nothing.

        Repeating a request with the same idempotency key returns the original order instead
        of charging again, so clients can safely retry after a lost response.
        """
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
                    raise OrderError(f"Only {item['available']} of {item['name']} left.")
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
                self.ledger.transfer(resident.account, SALES, total, "order", order_id, now)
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
            self.ledger.transfer(SALES, resident.account, order.total, "refund", order_id, now)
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
