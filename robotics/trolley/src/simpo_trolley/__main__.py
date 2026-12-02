"""Scan a simulated crop row: `uv run simpo-trolley-sim`.

With `--stability` it prints the tipping estimates and clearances instead.
"""

from __future__ import annotations

import sys

from simpo_lifter.stability import assess

from simpo_trolley.geometry import ON_FLOOR, ON_RAIL, RAIL_RISE, tyre_clearance_over_supports
from simpo_trolley.scout import Camera, estimate_minutes, pass_heights, rail_speed_for
from simpo_trolley.sim import RailWorld

CROP_BOTTOM, CROP_TOP = 1.0, 2.7  # the part of a high-wire crop the mast can show the cameras


def scan_row(rail_length: float = 12.0):
    camera = Camera()
    heights = pass_heights(CROP_BOTTOM, CROP_TOP, camera)
    world = RailWorld(rail_length=rail_length)
    scout, pictures = world.scan(heights, camera)
    return world, scout, pictures, heights


def print_stability() -> None:
    print(f"on the rail the trolley stands {RAIL_RISE * 1000:.0f} mm higher than on the floor")
    print(f"tyres clear the pipe supports by {tyre_clearance_over_supports() * 1000:.0f} mm")
    print(
        "standing on  tool plate  centre of mass  nearest edge  tips at  dead stop  speed allowed"
    )
    for name, g in (("floor", ON_FLOOR), ("rail", ON_RAIL)):
        for height in (g.travel_height, g.lift_max):
            s = assess(height, g.rated_load, g)
            allowed = rail_speed_for(height, g)
            print(
                f"{name:<11} {height:8.2f} m {s.cg_z:12.2f} m {s.smallest_margin:11.2f} m"
                f" {s.tipping_angle_deg():6.0f} deg {s.tipping_speed():7.2f} m/s"
                f" {allowed:10.2f} m/s"
            )


def main() -> None:
    if "--stability" in sys.argv:
        print_stability()
        return
    world, scout, pictures, heights = scan_row()
    print("camera heights:", ", ".join(f"{h:.2f} m" for h in heights))
    if scout.failed or world.crash:
        print(f"stopped: {scout.failed or world.crash}")
        return
    print(f"{len(pictures)} pictures per camera in {world.time / 60:.1f} minutes")
    print(
        f"ended {world.true_position:.2f} m along the rail, counted as {world.rail.position:.2f} m"
    )
    for length in (12.0, 100.0):
        minutes = estimate_minutes(length, heights)
        print(
            f"estimate for a {length:.0f} m path: {minutes:.0f} minutes for the two rows beside it"
        )


if __name__ == "__main__":
    main()
