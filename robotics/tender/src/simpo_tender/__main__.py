"""Collect seedlings from a simulated shelf: `uv run simpo-tender-sim`.

With `--reach` it prints which pots on the prototype shelf the arm can get to instead.
"""

from __future__ import annotations

import sys

from simpo_lifter.stability import assess

from simpo_tender.arm import ARM
from simpo_tender.geometry import RACK, ROW_DEPTHS, TENDER, TIER_DECKS, shelf_seat
from simpo_tender.sim import TenderWorld
from simpo_tender.tending import Unreachable, check, transfer


def collect(tier: int = 1):
    """Take a pot from the near row of a tier into the rack, then plant it back again."""
    site = shelf_seat(tier, 0)
    world = TenderWorld({site: True, **dict.fromkeys(RACK, False)})
    trace: list = []
    for moves in (transfer(site, RACK[0]), transfer(RACK[0], site)):
        controller = world.run(moves, trace=trace)
        if controller.failed or world.crash:
            break
    return world, controller, trace


def print_reach() -> None:
    print(f"working reach with the hand level: {ARM.working_reach:.2f} m from the arm's axis")
    for tier in range(len(TIER_DECKS)):
        for row in range(len(ROW_DEPTHS)):
            seat = shelf_seat(tier, row)
            try:
                check(seat)
                verdict = "reachable"
            except Unreachable as reason:
                verdict = f"NOT reachable ({str(reason).split(': ')[1]})"
            print(f"  {seat.name:<24} tab {seat.out:.2f} m out, {seat.height:.2f} m up: {verdict}")
    for height in (TENDER.travel_height, TENDER.lift_max):
        s = assess(height, TENDER.rated_load, TENDER)
        print(
            f"arm at {height:.2f} m: centre of mass {s.cg_z:.2f} m up, nearest edge "
            f"{s.smallest_margin:.2f} m, tips at {s.tipping_angle_deg():.0f} degrees"
        )


def main() -> None:
    if "--reach" in sys.argv:
        print_reach()
        return
    world, controller, trace = collect()
    print(" time  column   hand: across  along     up   holding")
    for time, column, x, y, z, held in trace[::150]:
        print(f"{time:5.1f} {column:7.2f} {x:13.2f} {y:6.2f} {z:6.2f}   {'yes' if held else 'no'}")
    if controller.failed or world.crash:
        print(f"stopped: {controller.failed or world.crash}")
    else:
        full = [seat.name for seat, pot in world.pots.items() if pot]
        print(f"finished after {world.time:.0f} s; pots now at: {', '.join(full)}")


if __name__ == "__main__":
    main()
