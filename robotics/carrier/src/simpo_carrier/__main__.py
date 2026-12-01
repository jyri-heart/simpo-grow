"""Drive a simulated Carrier around a room: `uv run simpo-carrier-sim`."""

from __future__ import annotations

from simpo_carrier.navigate import GoTo
from simpo_carrier.sim import World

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


def main() -> None:
    world, trace = drive_route()
    print(" time     x     y")
    for time, x, y in trace[::100]:
        print(f"{time:5.1f} {x:5.2f} {y:5.2f}")
    end = world.true_pose
    print(f"finished after {world.time:.1f} s at ({end.x:.2f}, {end.y:.2f})")


if __name__ == "__main__":
    main()
