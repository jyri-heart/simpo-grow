import pytest
from simpo_ledger import SALES, Ledger
from simpo_ledger.db import connect
from simpo_orders import DAILY_ALLOWANCE, MenuItem, OrderError, Shop

DAY = 86400.0
SOUP = MenuItem("soup", "Tomato soup", "With basil", 30, 5)
SALAD = MenuItem("salad", "Green salad", "Crisp leaves", 20, 2)


@pytest.fixture
def shop():
    db = connect()
    shop = Shop(db, Ledger(db, now=0.0))
    shop.set_menu_item(SOUP)
    shop.set_menu_item(SALAD)
    return shop


@pytest.fixture
def alice(shop):
    resident, _ = shop.register_resident("Alice", "Kasvihuonekatu 1", now=0.0)
    return resident


def stock(shop):
    return {item.id: item.available for item in shop.menu()}


def test_resident_is_found_by_token_only(shop):
    resident, token = shop.register_resident("Alice", "Kasvihuonekatu 1", now=0.0)
    assert shop.resident_by_token(token) == resident
    assert shop.resident_by_token("wrong") is None
    assert shop.resident_by_token(resident.id) is None


def test_placing_an_order_charges_the_wallet_and_reserves_stock(shop, alice):
    order = shop.place_order(alice, {"soup": 2, "salad": 1}, "k1", now=DAY)
    assert order.status == "placed"
    assert order.total == 80
    assert [(line.name, line.quantity) for line in order.lines] == [
        ("Green salad", 1),
        ("Tomato soup", 2),
    ]
    assert shop.ledger.balance(alice.account, now=DAY) == DAILY_ALLOWANCE - 80
    assert shop.ledger.balance(SALES, now=DAY) == 80
    assert stock(shop) == {"salad": 1, "soup": 3}
    assert shop.orders_for(alice) == [order]


def test_order_too_expensive_changes_nothing(shop, alice):
    with pytest.raises(OrderError, match="costs 120 credits and you have 100"):
        shop.place_order(alice, {"soup": 4}, "k1", now=DAY)
    assert stock(shop) == {"salad": 2, "soup": 5}
    assert shop.ledger.balance(alice.account, now=DAY) == 100
    assert shop.orders_for(alice) == []


def test_out_of_stock_changes_nothing(shop, alice):
    with pytest.raises(OrderError, match="Only 2 of Green salad left"):
        shop.place_order(alice, {"soup": 1, "salad": 3}, "k1", now=DAY)
    assert stock(shop) == {"salad": 2, "soup": 5}
    assert shop.ledger.balance(alice.account, now=DAY) == 100


@pytest.mark.parametrize("quantities", [{}, {"soup": 0}, {"soup": 21}, {"nope": 1}])
def test_invalid_orders_are_rejected(shop, alice, quantities):
    with pytest.raises(OrderError):
        shop.place_order(alice, quantities, "k1", now=DAY)
    assert shop.orders_for(alice) == []


def test_retrying_with_the_same_key_does_not_charge_twice(shop, alice):
    first = shop.place_order(alice, {"soup": 1}, "k1", now=DAY)
    again = shop.place_order(alice, {"soup": 1}, "k1", now=DAY + 5)
    assert again == first
    assert shop.ledger.balance(alice.account, now=DAY) == 70
    assert stock(shop)["soup"] == 4
    other = shop.place_order(alice, {"soup": 1}, "k2", now=DAY + 5)
    assert other.id != first.id


def test_cancelling_refunds_and_restocks(shop, alice):
    order = shop.place_order(alice, {"soup": 2}, "k1", now=DAY)
    cancelled = shop.cancel_order(alice, order.id, now=DAY + 60)
    assert cancelled.status == "cancelled"
    assert shop.ledger.balance(alice.account, now=DAY) == 100
    assert stock(shop)["soup"] == 5
    assert shop.ledger.total() == 0


def test_order_moves_through_the_stages_and_cannot_be_cancelled_once_started(shop, alice):
    order = shop.place_order(alice, {"soup": 1}, "k1", now=DAY)
    assert shop.open_orders() == [order]
    assert shop.advance_order(order.id, now=DAY + 1).status == "preparing"
    with pytest.raises(OrderError, match="no longer be cancelled"):
        shop.cancel_order(alice, order.id, now=DAY + 2)
    assert shop.advance_order(order.id, now=DAY + 3).status == "out_for_delivery"
    assert shop.advance_order(order.id, now=DAY + 4).status == "delivered"
    assert shop.open_orders() == []
    with pytest.raises(OrderError):
        shop.advance_order(order.id, now=DAY + 5)
    assert shop.ledger.balance(alice.account, now=DAY) == 70


def test_residents_cannot_touch_each_others_orders(shop, alice):
    bob, _ = shop.register_resident("Bob", "Kasvihuonekatu 2", now=0.0)
    order = shop.place_order(alice, {"soup": 1}, "k1", now=DAY)
    with pytest.raises(KeyError):
        shop.cancel_order(bob, order.id, now=DAY)
    assert shop.orders_for(bob) == []
    # The same idempotency key from another resident is a different order.
    assert shop.place_order(bob, {"soup": 1}, "k1", now=DAY).id != order.id


def test_updating_a_menu_item_replaces_price_and_stock(shop):
    shop.set_menu_item(MenuItem("soup", "Tomato soup", "With basil", 35, 9))
    soup = next(item for item in shop.menu() if item.id == "soup")
    assert (soup.price, soup.available) == (35, 9)
