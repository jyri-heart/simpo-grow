import pytest
from simpo_ledger import REDEEMED, Ledger
from simpo_ledger.db import connect
from simpo_orders import DAILY_ALLOWANCE, MenuItem, OrderError, Shop, suggest_allowance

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


def test_placing_an_order_redeems_credits_and_reserves_stock(shop, alice):
    order = shop.place_order(alice, {"soup": 2, "salad": 1}, "k1", now=DAY)
    assert order.status == "placed"
    assert order.total == 80
    assert [(line.name, line.quantity) for line in order.lines] == [
        ("Green salad", 1),
        ("Tomato soup", 2),
    ]
    assert shop.ledger.balance(alice.account, now=DAY) == DAILY_ALLOWANCE - 80
    assert shop.ledger.balance(REDEEMED, now=DAY) == 80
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


def test_new_residents_get_the_allowance_and_a_cap_of_three_days(shop, alice):
    assert shop.ledger.allowance(alice.account) == DAILY_ALLOWANCE
    assert shop.ledger.balance(alice.account, now=30 * DAY) == 3 * DAILY_ALLOWANCE


def test_spent_credits_leave_circulation(shop, alice):
    shop.place_order(alice, {"soup": 2}, "k1", now=DAY)
    assert shop.ledger.supply() == {"issued": 100, "redeemed": 60, "circulating": 40}


def test_refused_orders_are_counted_even_though_the_order_is_rolled_back(shop, alice):
    with pytest.raises(OrderError):
        shop.place_order(alice, {"salad": 3}, "k1", now=DAY)
    metrics = shop.metrics(since=0.0, now=2 * DAY)
    assert metrics["orders_refused_for_stock"] == 1
    assert metrics["portions_short"] == 1
    assert stock(shop) == {"salad": 2, "soup": 5}
    assert shop.orders_for(alice) == []


def test_write_off_removes_stock_and_counts_as_waste(shop):
    assert shop.write_off("soup", 3, now=DAY).available == 2
    with pytest.raises(OrderError, match="Only 2 of Tomato soup in stock"):
        shop.write_off("soup", 3, now=DAY)
    with pytest.raises(KeyError):
        shop.write_off("nope", 1, now=DAY)
    assert shop.metrics(since=0.0, now=2 * DAY)["portions_wasted"] == 3


def test_metrics_describe_a_period(shop, alice):
    bob, _ = shop.register_resident("Bob", "Kasvihuonekatu 2", now=0.0)
    shop.place_order(alice, {"soup": 3}, "k1", now=DAY)
    cancelled = shop.place_order(bob, {"salad": 1}, "k1", now=DAY)
    shop.cancel_order(bob, cancelled.id, now=DAY + 1)
    shop.write_off("soup", 1, now=DAY + 2)
    metrics = shop.metrics(since=0.0, now=3.5 * DAY)
    assert metrics["portions_served"] == 3  # the cancelled order does not count
    assert metrics["portions_wasted"] == 1
    assert metrics["waste_share"] == pytest.approx(0.25)
    assert metrics["shortage_share"] == 0
    assert metrics["residents"] == 2
    assert metrics["residents_with_full_balance"] == 1  # Bob, who has spent nothing
    assert metrics["credits"]["redeemed"] == 90
    assert shop.metrics(since=3 * DAY, now=3.5 * DAY)["portions_served"] == 0


def test_changing_the_allowance_applies_to_everyone_from_then_on(shop, alice):
    shop.set_allowance(50, now=DAY)
    assert shop.ledger.balance(alice.account, now=DAY) == 100  # what was earned is kept
    assert shop.ledger.balance(alice.account, now=2 * DAY) == 150
    assert shop.ledger.balance(alice.account, now=30 * DAY) == 150  # new cap, three days of 50
    carol, _ = shop.register_resident("Carol", "Kasvihuonekatu 3", now=DAY)
    assert shop.ledger.allowance(carol.account) == 50
    with pytest.raises(ValueError):
        shop.set_allowance(0, now=DAY)


@pytest.mark.parametrize(
    ("waste", "shortage", "expected"),
    [
        (0.02, 0.01, 100),  # going well: leave it
        (0.25, 0.00, 110),  # food thrown away: issue more
        (0.00, 0.20, 90),  # orders refused: issue less
        (0.25, 0.20, 90),  # both: shortage wins
    ],
)
def test_allowance_suggestion(waste, shortage, expected):
    assert suggest_allowance(100, waste, shortage) == expected


def test_allowance_suggestion_stays_within_bounds():
    assert suggest_allowance(30, 0.0, 0.5) == 30
    assert suggest_allowance(300, 0.5, 0.0) == 300
