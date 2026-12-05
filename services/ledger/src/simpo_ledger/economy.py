"""A year of residents earning and spending meal credits, to compare ways of running them.

Two ways are compared. In the first, the ledger's default, credits are made when a resident
earns them and unmade when they are spent. In the second a fixed amount goes round: allowances
are paid from a pool, spent credits return to it, and an empty pool pays nobody.

This is a model of behaviour that nobody has observed: the kinds of resident and their
shares are guesses. It follows the ledger's rules day by day in plain numbers, because the
ledger itself is too slow to run a thousand residents for a year. A test checks the two
against each other.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

ALLOWANCE = 100  # credits a day, as in the shop
CAP_DAYS = 3  # a balance stops growing at this many days of allowance, as in the shop


@dataclass(frozen=True)
class Kind:
    """A way of using credits. `wants(day, rng_week)` is the credits wanted that day."""

    name: str
    share: float  # of all residents
    weekday: int  # credits wanted Monday to Friday
    weekend: int  # credits wanted on Saturday and Sunday
    weeks_away: int = 0  # whole weeks a year with no orders at all


KINDS = (
    Kind("eats every day", 0.50, 100, 100),
    Kind("saves for the weekend", 0.20, 40, 250),
    Kind("eats half", 0.15, 50, 50),
    Kind("away three weeks a year", 0.15, 100, 100, weeks_away=3),
)


@dataclass(frozen=True)
class Rules:
    """One way of running the credits."""

    name: str
    pool_days: float | None = None  # fixed supply, in days of allowance per resident
    cap_days: float = CAP_DAYS
    resize: bool = False  # with a pool: enlarge it when residents join
    expiry: float = 0.0  # share of every balance returned to the pool each day


RULES = (
    Rules("made and unmade, cap 3 days (now)"),
    Rules("made and unmade, cap 1 day", cap_days=1),
    Rules("pool of 3 days each", pool_days=3),
    Rules("pool of 3 days, resized for newcomers", pool_days=3, resize=True),
    Rules("pool of 2 days each", pool_days=2),
    Rules("pool of 2 days, resized for newcomers", pool_days=2, resize=True),
    Rules("pool of 1 day each", pool_days=1),
    Rules("pool of 1 day, 10 % expiry a day", pool_days=1, expiry=0.10),
)


@dataclass
class Resident:
    kind: Kind
    joined: int
    away: frozenset[int]  # week numbers
    balance: int = 0
    owed: int = 0  # allowance earned that an empty pool has not paid yet

    def wants(self, day: int) -> int:
        if day // 7 in self.away:
            return 0
        return self.kind.weekend if day % 7 >= 5 else self.kind.weekday


@dataclass
class Result:
    rules: Rules
    days: int
    wanted: dict[str, int] = field(default_factory=dict)  # credits, by kind of resident
    unmet: dict[str, int] = field(default_factory=dict)
    lost_to_cap: int = 0  # allowance never earned because a balance was full
    earned: int = 0
    dry_days: int = 0  # days on which the pool could not pay everyone
    peak_held: float = 0.0  # most credits in residents' hands, in days of allowance each
    busiest: float = 0.0  # busiest day's spending against the average day

    def unmet_share(self, kind: str | None = None) -> float:
        names = [kind] if kind else list(self.wanted)
        wanted = sum(self.wanted[name] for name in names)
        return sum(self.unmet[name] for name in names) / wanted if wanted else 0.0


def residents(count: int, joined: int, rng: random.Random, kinds=KINDS) -> list[Resident]:
    people = []
    for kind in kinds:
        for _ in range(round(count * kind.share)):
            away = frozenset(rng.sample(range(52), kind.weeks_away))
            people.append(Resident(kind, joined, away))
    return people


def pay_allowances(people: list[Resident], pool: int | None, cap: int) -> tuple[int, int, bool]:
    """Pay a day's allowance in the order given. Returns (paid, lost to the cap, ran dry).

    Without a pool everyone is paid. With one, what it cannot pay stays owed.
    """
    paid = lost = 0
    dry = False
    for person in people:
        room = max(0, cap - person.balance)
        claim = person.owed + ALLOWANCE
        if claim > room:
            lost += claim - room
            claim = room
        pay = claim if pool is None else min(claim, max(0, pool - paid))
        dry = dry or pay < claim
        person.balance += pay
        person.owed = claim - pay
        paid += pay
    return paid, lost, dry


def run(
    rules: Rules,
    count: int = 1000,
    days: int = 364,
    newcomers: float = 0.10,
    seed: int = 1,
    shuffle: bool = True,
) -> Result:
    """Run `count` residents for `days`. Half-way, `newcomers` more move in.

    The supply of a pool is set for the first residents. Unless the rules resize it, it stays
    there when the newcomers arrive.
    """
    rng = random.Random(seed)
    people = residents(count, 0, rng)
    cap = round(rules.cap_days * ALLOWANCE)
    pool = None if rules.pool_days is None else round(rules.pool_days * ALLOWANCE * len(people))
    result = Result(rules, days)
    for kind in KINDS:
        result.wanted[kind.name] = result.unmet[kind.name] = 0
    result.wanted["newcomers"] = result.unmet["newcomers"] = 0
    spending = []

    for day in range(days):
        if day == days // 2 and newcomers:
            new = residents(round(count * newcomers), day, rng, kinds=KINDS[:1])
            people += new
            if pool is not None and rules.resize:
                pool += round(rules.pool_days * ALLOWANCE * len(new))
        if shuffle:
            rng.shuffle(people)

        paid, lost, dry = pay_allowances(people, pool, cap)
        result.earned += paid
        result.lost_to_cap += lost
        result.dry_days += dry
        if pool is not None:
            pool -= paid
        held = sum(person.balance for person in people)
        result.peak_held = max(result.peak_held, held / ALLOWANCE / len(people))

        spent_today = 0
        for person in people:
            want = person.wants(day)
            spend = min(want, person.balance)
            person.balance -= spend
            expired = int(person.balance * rules.expiry)
            person.balance -= expired
            name = "newcomers" if person.joined else person.kind.name
            result.wanted[name] += want
            result.unmet[name] += want - spend
            spent_today += spend
            if pool is not None:
                pool += spend + expired
        spending.append(spent_today)

    result.busiest = max(spending) / (sum(spending) / len(spending))
    return result


def table(results: list[Result]) -> str:
    kinds = [*(kind.name for kind in KINDS), "newcomers"]
    short = ["daily", "weekend", "half", "away", "new"]
    head = f"{'rules':<40}{'unmet':>7}" + "".join(f"{name:>9}" for name in short)
    head += f"{'dry days':>10}{'held':>7}{'busiest':>9}"
    lines = [head]
    for result in results:
        line = f"{result.rules.name:<40}{result.unmet_share():>7.1%}"
        line += "".join(f"{result.unmet_share(kind):>9.1%}" for kind in kinds)
        line += f"{result.dry_days:>10}{result.peak_held:>6.1f}d{result.busiest:>8.2f}x"
        lines.append(line)
    return "\n".join(lines)
