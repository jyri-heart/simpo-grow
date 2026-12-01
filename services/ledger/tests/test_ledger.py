import pytest
from simpo_ledger import ISSUANCE, SALES, InsufficientFunds, Ledger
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
    ledger.transfer(ALICE, SALES, 1, "order", "o1", now=864.0 * 1.5)
    assert ledger.balance(ALICE, now=864.0 * 1.5) == 0
    assert ledger.balance(ALICE, now=864.0 * 2) == 1
    kinds = [(t.kind, t.from_account, t.amount) for t in ledger.history(ALICE)]
    assert kinds == [("order", ALICE, 1), ("allowance", ISSUANCE, 1)]


def test_cannot_spend_more_than_the_balance(ledger):
    with pytest.raises(InsufficientFunds) as error:
        ledger.transfer(ALICE, SALES, 101, "order", "o1", now=DAY)
    assert (error.value.balance, error.value.needed) == (100, 101)
    assert ledger.balance(ALICE, now=DAY) == 100
    assert ledger.balance(SALES, now=DAY) == 0
    assert ledger.history(ALICE) == []  # the failed attempt left no trace


def test_accounts_without_allowance_only_hold_what_they_receive(ledger):
    assert ledger.balance(BOB, now=10 * DAY) == 0
    ledger.transfer(ALICE, BOB, 30, "gift", "", now=DAY)
    assert ledger.balance(BOB, now=10 * DAY) == 30
    assert ledger.balance(ALICE, now=DAY) == 70


def test_credits_are_conserved(ledger):
    ledger.transfer(ALICE, SALES, 40, "order", "o1", now=DAY)
    ledger.transfer(SALES, ALICE, 40, "refund", "o1", now=DAY)
    ledger.transfer(ALICE, BOB, 25, "gift", "", now=2 * DAY)
    assert ledger.total() == 0
    assert ledger.balance(ISSUANCE, now=2 * DAY) == -200


def test_invalid_transfers_are_rejected(ledger):
    with pytest.raises(ValueError):
        ledger.transfer(ALICE, SALES, 0, "order", "", now=DAY)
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
        ledger.transfer(ALICE, SALES, 10, "order", "o1", now=DAY)
        raise RuntimeError("the rest of the order failed")
    assert ledger.balance(ALICE, now=DAY) == 100
    assert ledger.balance(SALES, now=DAY) == 0


def test_data_survives_reopening_the_file(tmp_path):
    path = tmp_path / "simpo.sqlite3"
    ledger = Ledger(connect(path), now=0.0)
    ledger.open_account(ALICE, allowance_per_day=100, now=0.0)
    ledger.transfer(ALICE, SALES, 60, "order", "o1", now=DAY)
    reopened = Ledger(connect(path), now=5 * DAY)
    assert reopened.balance(ALICE, now=DAY) == 40
    assert reopened.balance(SALES, now=DAY) == 60
