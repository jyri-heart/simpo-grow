"""Drive a simulated Carrier around a room: `uv run simpo-carrier-sim`.

With `--sizing` it prints what the base can carry and for how long instead.
"""

from __future__ import annotations

import sys

from simpo_carrier.navigate import GoTo
from simpo_carrier.sim import World
from simpo_carrier.sizing import LOADS, Base, Load, size, table

DT = 0.02  # control cycle, seconds
ROUTE = [(4.5, 1.0), (4.5, 3.0), (1.5, 3.0), (1.0, 1.0)]


def drive_route(
    route=ROUTE, timeout: float = 120.0
) -> tuple[World, list[tuple[float, float, float]]]:
    """Follow the route in simulation. Returns the world and a trace of (time, x, y)."""
    world = World()
    base = world.base()
    controller = GoTo()
    trace = []
    for goal in route:
        while not controller.arrived(base.pose, goal) and world.time < timeout:
            base.command(controller.twist(base.pose, goal), world.time)
            base.step(world.time, DT, bumper=world.touching_wall())
            world.advance(DT)
            trace.append((world.time, world.true_pose.x, world.true_pose.y))
    return world, trace


def print_sizing() -> None:
    b = Base()
    print(f"Carrier: {b.kg:.0f} kg empty, {b.speed} m/s, {b.battery_wh:.0f} Wh battery (estimates)")
    print(table(b))
    print()
    usual = size(LOADS[2], b)
    print(
        f"two crates of fruit: {usual.kg:.0f} kg in all, {usual.cruise_w:.0f} W at full speed, "
        f"{usual.hours:.1f} h or {usual.km:.0f} km on a charge"
    )
    rough = size(LOADS[2], Base(rolling=0.06))
    print(f"on a rough floor, twice the resistance: {rough.cruise_w:.0f} W, {rough.hours:.1f} h")
    big = size(LOADS[2], Base(caster_r=0.0625))
    print(f"casters climb a {usual.sill_mm:.0f} mm edge; with 125 mm casters, {big.sill_mm:.0f} mm")
    back = size(Load("two crates of fruit, set 10 cm too far back", 32, 0.44, from_rear=0.2), b)
    print(
        f"the same load set 10 cm too far back lifts the casters at {back.tips_back_at:.1f} m/s2 "
        f"(it starts at {b.accel} m/s2)"
    )


def main() -> None:
    if "--sizing" in sys.argv:
        print_sizing()
        return
    world, trace = drive_route()
    print(" time     x     y")
    for time, x, y in trace[::100]:
        print(f"{time:5.1f} {x:5.2f} {y:5.2f}")
    end = world.true_pose
    print(f"finished after {world.time:.1f} s at ({end.x:.2f}, {end.y:.2f})")


if __name__ == "__main__":
    main()
