"""Estimates for the rack module: `uv run simpo-crane-sim`.

Prints how long the crane takes and whether one crane and one work cell keep up.
With `--space` it compares the floor use of different module shapes instead.
"""

from __future__ import annotations

import sys

from simpo_crane.crane import Crane, day, times
from simpo_crane.layout import BASE, VARIANTS, table


def print_crane() -> None:
    crane = Crane()
    print(
        f"crane: {crane.travel_speed} m/s along the aisle, {crane.hoist_speed} m/s up and down, "
        f"{crane.fork_s:.0f} s to take or set down a tray"
    )
    print(f"{'layout':<36}{'trays':>6}{'fetch':>8}{'longest':>9}{'swap':>8}{'swaps/h':>9}")
    for m in VARIANTS[1:]:
        t = times(m, crane)
        print(
            f"{m.name:<36}{m.trays:>6}{t.fetch_s:>6.0f} s{t.longest_fetch_s:>7.0f} s"
            f"{t.swap_s:>6.0f} s{t.swaps_per_hour:>9.0f}"
        )
    print()
    print("a day in one module of the site concept, 10 minutes of robot work per tray:")
    print(f"{'trays come to the work cell':<44}{'a day':>7}{'crane':>8}{'cell':>8}{'takes':>8}")
    cases = (
        ("6 times per crop, one station", 6, 1),
        ("6 times per crop, two stations", 6, 2),
        ("every tray every third day, two stations", 35 / 3, 2),
        ("every tray every day, two stations", 35, 2),
        ("every tray every day, six stations", 35, 6),
    )
    for name, visits, stations in cases:
        d = day(BASE, crane, visits_per_cycle=visits, stations=stations)
        verdict = "" if d.fits else "  does not fit in a day"
        print(
            f"{name:<44}{d.visits:>7.0f}{d.crane_hours:>6.1f} h{d.cell_hours:>6.1f} h"
            f"{d.hours:>6.1f} h{verdict}"
        )


def main() -> None:
    if "--space" in sys.argv:
        print(table())
        return
    print_crane()


if __name__ == "__main__":
    main()
