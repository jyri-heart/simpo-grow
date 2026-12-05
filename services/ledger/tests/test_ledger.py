import pytest
from simpo_ledger import ISSUANCE, POOL, REDEEMED, InsufficientFunds, Ledger
from simpo_ledger.db import connect, transaction

DAY = 86400.0
ALICE = "resident:alice"
BOB = "resident:bob"


@pytest.fixture
def ledger():
    ledger = Ledger(connect(), now=0.0)
    ledger.open_account(ALICE, allowance_per_day=100, now=0.0)
    ledger.open_account(BOB, allowance_per_day=0, now=0.0)
    return ledger


def test_allowance_accrues_continuously_in_whole_credits(ledger):
    assert ledger.balance(ALICE, now=0.0) == 0
    assert ledger.balance(ALICE, now=863.0) == 0
    assert ledger.balance(ALICE, now=864.0) == 1
    assert ledger.balance(ALICE, now=DAY / 2) == 50
    assert ledger.balance(ALICE, now=10 * DAY) == 1000


def test_reading_the_balance_writes_nothing(ledger):
    ledger.balance(ALICE, now=DAY)
    assert ledger.history(ALICE) == []


def test_spending_settles_the_allowance_and_keeps_the_fraction(ledger):
    # 1.5 credits earned; one is settled and spent, the half keeps accruing.
    ledger.transfer(ALICE, REDEEMED, 1, "order", "o1", now=864.0 * 1.5)
    assert ledger.balance(ALICE, now=864.0 * 1.5) == 0
    assert ledger.balance(ALICE, now=864.0 * 2) == 1
    kinds = [(t.kind, t.from_account, t.amount) for t in ledger.history(ALICE)]
    assert kinds == [("order", ALICE, 1), ("allowance", ISSUANCE, 1)]


def test_cannot_spend_more_than_the_balance(ledger):
    with pytest.raises(InsufficientFunds) as error:
        ledger.transfer(ALICE, REDEEMED, 101, "order", "o1", now=DAY)
    assert (error.value.balance, error.value.needed) == (100, 101)
    assert ledger.balance(ALICE, now=DAY) == 100
    assert ledger.balance(REDEEMED, now=DAY) == 0
    assert ledger.history(ALICE) == []  # the failed attempt left no trace


def test_accounts_without_allowance_only_hold_what_they_receive(ledger):
    assert ledger.balance(BOB, now=10 * DAY) == 0
    ledger.transfer(ALICE, BOB, 30, "gift", "", now=DAY)
    assert ledger.balance(BOB, now=10 * DAY) == 30
    assert ledger.balance(ALICE, now=DAY) == 70


def test_credits_are_conserved(ledger):
    ledger.transfer(ALICE, REDEEMED, 40, "order", "o1", now=DAY)
    ledger.transfer(REDEEMED, ALICE, 40, "refund", "o1", now=DAY)
    ledger.transfer(ALICE, BOB, 25, "gift", "", now=2 * DAY)
    assert ledger.total() == 0
    assert ledger.balance(ISSUANCE, now=2 * DAY) == -200


def test_invalid_transfers_are_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.transfer(ALICE, REDEEMED, 0, "order", "", now=DAY)
    with pytest.raises(KeyError):
        ledger.transfer(ALICE, "resident:nobody", 1, "gift", "", now=DAY)
    with pytest.raises(KeyError):
        ledger.balance("resident:nobody", now=DAY)
    assert ledger.history(ALICE) == []


def test_transfer_rolls_back_with_an_enclosing_transaction():
    db = connect()
    ledger = Ledger(db, now=0.0)
    ledger.open_account(ALICE, allowance_per_day=100, now=0.0)
    with pytest.raises(RuntimeError), transaction(db):
        ledger.transfer(ALICE, REDEEMED, 10, "order", "o1", now=DAY)
        raise RuntimeError("the rest of the order failed")
    assert ledger.balance(ALICE, now=DAY) == 100
    assert ledger.balance(REDEEMED, now=DAY) == 0


def test_data_survives_reopening_the_file(tmp_path):
    path = tmp_path / "simpo.sqlite3"
    ledger = Ledger(connect(path), now=0.0)
    ledger.open_account(ALICE, allowance_per_day=100, now=0.0)
    ledger.transfer(ALICE, REDEEMED, 60, "order", "o1", now=DAY)
    reopened = Ledger(connect(path), now=5 * DAY)
    assert reopened.balance(ALICE, now=DAY) == 40
    assert reopened.balance(REDEEMED, now=DAY) == 60


@pytest.fixture
def capped():
    ledger = Ledger(connect(), now=0.0)
    ledger.open_account(ALICE, allowance_per_day=100, now=0.0, balance_cap=300)
    return ledger


def test_balance_stops_growing_at_the_cap(capped):
    assert capped.balance(ALICE, now=2 * DAY) == 200
    assert capped.balance(ALICE, now=3 * DAY) == 300
    assert capped.balance(ALICE, now=30 * DAY) == 300


def test_time_spent_at_the_cap_is_not_made_up_after_spending(capped):
    capped.transfer(ALICE, REDEEMED, 300, "order", "o1", now=30 * DAY)
    assert capped.balance(ALICE, now=30 * DAY) == 0  # not refilled from the 27 idle days
    assert capped.balance(ALICE, now=31 * DAY) == 100
    assert capped.supply() == {"issued": 300, "redeemed": 300, "circulating": 0}


def test_spending_below_the_cap_keeps_earning_without_loss(capped):
    capped.transfer(ALICE, REDEEMED, 150, "order", "o1", now=2 * DAY)
    assert capped.balance(ALICE, now=2 * DAY) == 50
    assert capped.balance(ALICE, now=4 * DAY) == 250
    assert capped.balance(ALICE, now=9 * DAY) == 300


def test_a_refund_may_lift_a_balance_over_the_cap_but_it_then_earns_nothing(capped):
    capped.transfer(ALICE, REDEEMED, 100, "order", "o1", now=3 * DAY)
    capped.transfer(REDEEMED, ALICE, 100, "refund", "o1", now=4 * DAY + 1)
    assert capped.balance(ALICE, now=4 * DAY + 1) == 400  # 200 kept, 100 earned, 100 refunded
    assert capped.balance(ALICE, now=40 * DAY) == 400


def test_changing_the_allowance_keeps_what_was_earned(capped):
    capped.set_allowance(ALICE, allowance_per_day=50, balance_cap=150, now=DAY)
    assert capped.balance(ALICE, now=DAY) == 100
    assert capped.balance(ALICE, now=2 * DAY) == 150
    assert capped.balance(ALICE, now=9 * DAY) == 150
    assert capped.allowance(ALICE) == 50 and capped.balance_cap(ALICE) == 150


def test_supply_counts_what_residents_hold(capped):
    capped.transfer(ALICE, REDEEMED, 120, "order", "o1", now=2 * DAY)
    assert capped.supply() == {"issued": 200, "redeemed": 120, "circulating": 80}
    assert capped.total() == 0


def test_database_from_before_caps_and_redemption_is_upgraded(tmp_path):
    path = tmp_path / "old.sqlite3"
    old = connect(path)
    old.executescript(
        """
        CREATE TABLE accounts (
            id TEXT PRIMARY KEY, may_overdraw INTEGER NOT NULL DEFAULT 0,
            allowance_per_day INTEGER NOT NULL DEFAULT 0, accrued_until REAL NOT NULL);
        CREATE TABLE transfers (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at REAL NOT NULL,
            from_account TEXT NOT NULL REFERENCES accounts(id),
            to_account TEXT NOT NULL REFERENCES accounts(id),
            amount INTEGER NOT NULL, kind TEXT NOT NULL, reference TEXT NOT NULL DEFAULT '');
        INSERT INTO accounts VALUES ('system:issuance', 1, 0, 0), ('system:sales', 0, 0, 0),
            ('resident:alice', 0, 100, 86400);
        INSERT INTO transfers (created_at, from_account, to_account, amount, kind) VALUES
            (86400, 'system:issuance', 'resident:alice', 100, 'allowance'),
            (86400, 'resident:alice', 'system:sales', 60, 'order');
        """
    )
    old.close()
    ledger = Ledger(connect(path), now=2 * DAY)
    assert ledger.balance(REDEEMED, now=2 * DAY) == 60
    assert ledger.balance(ALICE, now=DAY) == 40
    ledger.transfer(REDEEMED, ALICE, 60, "refund", "o1", now=DAY)  # old orders can be refunded
    assert ledger.total() == 0
    ledger.cap_uncapped_accounts(days=3)
    assert ledger.balance_cap(ALICE) == 300


@pytest.fixture
def pooled():
    ledger = Ledger(connect(), now=0.0)
    ledger.open_account(ALICE, allowance_per_day=100, now=0.0, balance_cap=300)
    ledger.open_account(BOB, allowance_per_day=100, now=0.0, balance_cap=300)
    ledger.set_pool(250, now=0.0)
    return ledger


def test_with_a_pool_the_supply_is_fixed_and_spent_credits_return(pooled):
    assert pooled.spent_account == POOL
    assert pooled.supply() == {"issued": 250, "redeemed": 0, "pool": 250, "circulating": 0}
    pooled.transfer(ALICE, POOL, 80, "order", "o1", now=DAY)
    assert pooled.supply() == {"issued": 250, "redeemed": 0, "pool": 230, "circulating": 20}
    assert pooled.total() == 0


def test_nobody_earns_from_an_empty_pool(pooled):
    pooled.transfer(ALICE, BOB, 1, "gift", "", now=2 * DAY)  # settles both: 200 + 50
    assert pooled.supply()["pool"] == 0
    assert pooled.balance(ALICE, now=3 * DAY) == 199
    assert pooled.balance(BOB, now=3 * DAY) == 51
    pooled.transfer(ALICE, POOL, 100, "order", "o1", now=3 * DAY)
    # The pool holds 100 again, and both are shown it: whoever orders first gets it.
    assert pooled.balance(ALICE, now=3 * DAY) == 199
    assert pooled.balance(BOB, now=3 * DAY) == 151
    pooled.transfer(BOB, POOL, 1, "order", "o2", now=3 * DAY)
    assert pooled.balance(ALICE, now=3 * DAY) == 100


def test_the_pool_can_be_resized_but_not_below_what_residents_hold(pooled):
    pooled.transfer(ALICE, POOL, 1, "order", "o1", now=DAY)  # Alice holds 99
    pooled.set_pool(500, now=DAY)
    assert pooled.supply()["pool"] == 401
    pooled.set_pool(99, now=DAY)
    assert pooled.supply() == {"issued": 99, "redeemed": 0, "pool": 0, "circulating": 99}
    with pytest.raises(ValueError):
        pooled.set_pool(98, now=DAY)


def test_a_refund_can_push_the_pool_below_zero_and_earning_waits(pooled):
    pooled.transfer(ALICE, POOL, 100, "order", "o1", now=DAY)  # Alice 0, pool 250
    pooled.transfer(BOB, POOL, 1, "order", "o2", now=2.5 * DAY)  # Bob earned 250: pool 1
    pooled.transfer(ALICE, BOB, 1, "gift", "", now=2.5 * DAY)  # Alice takes the last credit
    assert pooled.supply()["pool"] == 0
    pooled.transfer(POOL, ALICE, 100, "refund", "o1", now=2.5 * DAY)
    assert pooled.supply()["pool"] == -100
    assert pooled.supply()["circulating"] == 350
    assert pooled.balance(ALICE, now=3 * DAY) == 100


def test_a_pooled_ledger_is_still_pooled_when_reopened(tmp_path):
    path = tmp_path / "ledger.db"
    ledger = Ledger(connect(path), now=0.0)
    ledger.set_pool(100, now=0.0)
    assert Ledger(connect(path), now=DAY).spent_account == POOL
