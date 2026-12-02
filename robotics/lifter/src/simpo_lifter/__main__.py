"""Move a tray between levels of a simulated bay: `uv run simpo-lifter-sim`.

With `--stability` it prints the tipping estimates instead.
"""

from __future__ import annotations

import sys

from simpo_lifter.handling import pick, place
from simpo_lifter.sim import Bay, LifterWorld
from simpo_lifter.stability import print_table

HANDOVER, LEVELS = 0.35, (0.50, 1.00, 1.50)  # support heights: a Carrier's deck, and the bay
TRAY_KG = 5.0


def move_tray(source: float = HANDOVER, target: float = LEVELS[2]):
    """Take a tray from one support height to another. Returns the world and a trace."""
    world = LifterWorld(Bay({HANDOVER: None, **dict.fromkeys(LEVELS)} | {source: TRAY_KG}))
    trace: list = []
    for moves in (pick(source, TRAY_KG), place(target, TRAY_KG)):
        handler = world.run(moves, trace=trace)
        if handler.failed or world.crash:
            break
    return world, handler, trace


def main() -> None:
    if "--stability" in sys.argv:
        print_table()
        return
    world, handler, trace = move_tray()
    print(" time  driven in  forks  tray on forks")
    for time, driven, height, tray in trace[::150]:
        print(f"{time:5.1f} {driven:9.2f} {height:7.2f}  {'yes' if tray else 'no'}")
    if handler.failed or world.crash:
        print(f"stopped: {handler.failed or world.crash}")
    else:
        print(f"finished after {world.time:.0f} s; trays now at {world.bay.trays}")


if __name__ == "__main__":
    main()
