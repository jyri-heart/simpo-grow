from simpo_ledger import POOL, Ledger
from simpo_ledger.db import connect
from simpo_ledger.economy import ALLOWANCE, KINDS, RULES, Resident, Rules, pay_allowances, run

DAY = 86400.0


def by_name(start: str) -> Rules:
    return next(rules for rules in RULES if rules.name.startswith(start))


def small(rules: Rules):
    return run(rules, count=200, days=182)


def test_a_pool_as_large_as_the_caps_allow_changes_nothing():
    now, pooled = small(by_name("made and unmade, cap 3")), small(by_name("pool of 3 days each"))
    assert pooled.dry_days == 0
    assert pooled.unmet == now.unmet
    assert pooled.earned == now.earned


def test_a_small_pool_takes_meals_from_those_who_eat_every_day():
    now, pooled = small(by_name("made and unmade, cap 3")), small(by_name("pool of 1 day each"))
    assert now.unmet_share("eats every day") == 0
    assert pooled.unmet_share("eats every day") > 0.3
    assert pooled.dry_days > 150


def test_a_lower_cap_costs_only_those_who_save():
    low = small(by_name("made and unmade, cap 1"))
    assert low.unmet_share("eats every day") == 0
    assert low.unmet_share("saves for the weekend") > 0.3
    assert low.busiest < small(by_name("made and unmade, cap 3")).busiest


def test_a_pool_that_is_not_resized_runs_dry_when_residents_join():
    fixed, resized = small(by_name("pool of 2 days each")), small(by_name("pool of 2 days, res"))
    assert resized.dry_days == 0
    assert fixed.dry_days > 0
    assert fixed.unmet_share("newcomers") > 0


def test_credits_are_neither_made_nor_lost_in_a_run():
    result = small(by_name("pool of 2 days each"))
    spent = sum(result.wanted.values()) - sum(result.unmet.values())
    assert 0 <= result.earned - spent <= result.peak_held * ALLOWANCE * 220 + 1


def test_the_model_pays_as_the_ledger_does():
    ledger = Ledger(connect(), now=0.0)
    people = [Resident(KINDS[0], 0, frozenset()), Resident(KINDS[2], 0, frozenset())]
    names = ["resident:a", "resident:b"]
    for name in names:
        ledger.open_account(name, ALLOWANCE, now=0.0, balance_cap=3 * ALLOWANCE)
    ledger.set_pool(130, now=0.0)
    pool = 130
    for day in range(1, 15):
        for person, name in zip(people, names, strict=True):
            paid, _, _ = pay_allowances([person], pool, 3 * ALLOWANCE)
            spend = min(person.wants(day), person.balance)
            person.balance -= spend
            pool += spend - paid
            assert ledger.balance(name, now=day * DAY) == person.balance + spend
            if spend:
                ledger.transfer(name, POOL, spend, "order", "", now=day * DAY)
        assert ledger.supply()["pool"] == pool
