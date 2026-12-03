"""Estimates for the rack module: `uv run simpo-crane-sim`.

Prints how long the crane takes and whether one crane and one work cell keep up.
With `--space` it compares the floor use of different module shapes instead, and with
`--build` it estimates how long the crane would take to fit out its own module. With
`--cassette` it sizes the frame of the level cassette.
"""

from __future__ import annotations

import sys
from dataclasses import replace

from simpo_crane.build import Build, plan, upright_frames
from simpo_crane.cassette import TRAY_FULL_KG, Frame, check
from simpo_crane.cassette import table as cassette_table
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


def print_build() -> None:
    b = Build()
    print("fitting out one rack module with its own crane (all times are assumptions)")
    print(
        f"{'layout':<36}{'cassettes':>10}{'crane':>8}{'days':>6}{'by hand':>9}{'all by hand':>13}"
    )
    for m in (BASE, *VARIANTS[2:5]):
        p = plan(m, build=b)
        print(
            f"{m.name:<36}{p.cassettes:>10}{p.crane_h:>6.0f} h{p.days:>6.1f}"
            f"{p.hand_h:>7.0f} h{p.all_by_hand_h:>11.0f} h"
        )
    p = plan(BASE, build=b)
    print()
    print(
        f"one cassette weighs about {p.cassette_kg:.0f} kg, "
        f"a full tray about {TRAY_FULL_KG:.0f} kg: the crane that carries trays can carry it"
    )
    print(
        f"the crane needs {p.crane_s_per_cassette:.0f} s for a cassette on average; "
        f"bringing them all takes one carrier {p.supply_h:.0f} h"
    )
    print(
        f"people still put up {upright_frames(BASE)} upright frames, the rails and the crane: "
        f"{p.hand_h:.0f} hours of work"
    )
    print(
        f"the crane takes over {p.saved_h:.0f} of {p.all_by_hand_h:.0f} hours, "
        f"{100 * p.robot_share:.0f} % of the work inside the hall"
    )
    twice = plan(BASE, build=replace(b, set_s=2 * b.set_s, retry_share=0.2))
    print(
        f"if setting down takes twice as long and one in five needs a second go: "
        f"{twice.crane_h:.0f} h, {twice.days:.1f} days"
    )


def print_cassette() -> None:
    c = check()
    span = BASE.tray_l + BASE.position_gap
    print(f"level cassette under a {TRAY_FULL_KG:.0f} kg tray, hooks {span} m apart")
    print(cassette_table())
    print()
    f = Frame()
    print(
        f"chosen: two {c.beam.name} beams; frame {f.frame_kg():.0f} kg, "
        f"cassette {c.cassette_kg:.0f} kg with lamps, gutter and plugs"
    )
    print(
        f"sag {c.sag_mm:.1f} mm in the middle, {c.end_slope_mm_per_m:.1f} mm per metre at the "
        f"hooks; {c.stress_mpa:.0f} MPa when a tray is set down, {c.safety:.1f} times below yield"
    )
    heavy = check(tray_kg=150)
    print(f"with a 150 kg tray: sag {heavy.sag_mm:.1f} mm, {heavy.safety:.1f} times below yield")


def main() -> None:
    if "--cassette" in sys.argv:
        print_cassette()
        return
    if "--build" in sys.argv:
        print_build()
        return
    if "--space" in sys.argv:
        print(table())
        return
    print_crane()


if __name__ == "__main__":
    main()
