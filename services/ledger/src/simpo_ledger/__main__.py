"""Compare ways of running the meal credits: `uv run simpo-ledger-sim`."""

from __future__ import annotations

import argparse

from simpo_ledger.economy import KINDS, RULES, run, table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--residents", type=int, default=1000)
    parser.add_argument("--days", type=int, default=364)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    print(f"{args.residents} residents for {args.days} days; a tenth more move in half-way.")
    print("The kinds of resident and their shares are guesses:")
    for kind in KINDS:
        away = f", away {kind.weeks_away} weeks" if kind.weeks_away else ""
        wants = f"wants {kind.weekday} a weekday, {kind.weekend} at weekends{away}"
        print(f"  {kind.share:>4.0%}  {kind.name}: {wants}")
    print()
    print(table([run(rules, args.residents, args.days, seed=args.seed) for rules in RULES]))
    print()
    print("unmet: credits residents wanted to spend and did not have, of all they wanted,")
    print("  in all and by kind of resident. dry days: the pool could not pay everyone.")
    print("held: most credits in residents' hands at once, in days of allowance each.")
    print("busiest: the busiest day's orders against an average day.")


if __name__ == "__main__":
    main()
