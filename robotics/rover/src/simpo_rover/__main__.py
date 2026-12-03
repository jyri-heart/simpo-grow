"""Run a simulated delivery: `uv run simpo-rover-sim`.

With `--rules`, `--slopes` or `--heat` it prints that table of estimates instead.
With `--fit run.csv [more.csv ...]` it analyses measured runs of the box; see
hardware/robots/delivery-rover/box-test/README.md.
"""

from __future__ import annotations

import sys

from simpo_rover import boxtest
from simpo_rover.geometry import ROVER
from simpo_rover.rules import violations
from simpo_rover.sim import Leg, Trip
from simpo_rover.supervisor import speed_for_slope
from simpo_rover.thermal import COLD_LIMIT, HOT_LIMIT, THERMOBOX

PATH = [Leg(150), Leg(60, 4.0), Leg(200), Leg(40, -5.0), Leg(150)]  # 600 m with two slopes
GRIPS = (("dry asphalt", 0.7), ("wet asphalt", 0.4), ("packed snow", 0.25), ("ice", 0.1))


def print_rules() -> None:
    spec = ROVER.spec()
    print(f"size {spec.length:.2f} x {spec.width:.2f} x {spec.height:.2f} m, ", end="")
    print(f"{spec.mass_with_load:.0f} kg with load, {spec.top_speed * 3.6:.1f} km/h, ", end="")
    print(f"{spec.motor_power:.0f} W")
    broken = violations(spec)
    print("\n".join(broken) if broken else "inside every limit that is checked")


def print_slopes() -> None:
    load = ROVER.rated_load
    x, z = ROVER.centre_of_mass(load)
    print(f"mass {ROVER.mass(load):.0f} kg, centre of mass {z:.2f} m up, ", end="")
    print(f"{ROVER.front_share(load) * 100:.0f} % of the weight on the front wheels")
    for direction, angle in ROVER.tipping_angles(load).items():
        print(f"tips {direction} at {angle:.0f} deg")
    print(
        f"{'ground':<13}{'holds facing up':>16}{'facing down':>13}{'stops from top speed':>22}"
        f"{'speed down 5 deg':>18}"
    )
    for name, grip in GRIPS:
        up = ROVER.holding_slope(load, grip, "uphill")
        down = ROVER.holding_slope(load, grip, "downhill")
        stop = ROVER.stopping_distance(ROVER.top_speed, load, grip)
        speed = speed_for_slope(ROVER, load, 5.0, grip)
        print(f"{name:<13}{up:>12.0f} deg{down:>9.0f} deg{stop:>20.2f} m{speed:>14.1f} m/s")


def print_heat() -> None:
    print(f"the box loses {THERMOBOX.loss:.2f} W for each degree of difference")
    print(f"{'contents':<34}{'outside':>9}{'holds for':>12}")
    rows = [
        ("hot, 0.5 kg (one meal)", 0.5, 75, -20, HOT_LIMIT, {}),
        ("hot, 0.5 kg with 2 kg hot water", 0.5, 75, -20, HOT_LIMIT, {"ballast_kg": 2.0}),
        ("hot, 4 kg (a full box)", 4.0, 75, -20, HOT_LIMIT, {}),
        ("hot, 4 kg (a full box)", 4.0, 75, 15, HOT_LIMIT, {}),
        ("chilled, 0.5 kg", 0.5, 3, 25, COLD_LIMIT, {}),
        ("chilled, 0.5 kg with 0.5 kg ice", 0.5, 3, 25, COLD_LIMIT, {"ice_kg": 0.5}),
        ("chilled, 4 kg", 4.0, 3, 25, COLD_LIMIT, {}),
    ]
    for name, kg, start, ambient, limit, extra in rows:
        minutes = THERMOBOX.hold_minutes(kg, start, ambient, limit, **extra)
        print(f"{name:<34}{ambient:>6} °C{minutes:>8.0f} min")


def main() -> None:
    if "--rules" in sys.argv:
        return print_rules()
    if "--slopes" in sys.argv:
        return print_slopes()
    if "--heat" in sys.argv:
        return print_heat()
    if "--fit" in sys.argv:
        paths = sys.argv[sys.argv.index("--fit") + 1 :]
        if not paths:
            sys.exit("give at least one CSV file after --fit")
        return print(boxtest.report([boxtest.load(path) for path in paths]))
    trip = Trip(path=PATH)
    trip.run()
    print(
        f"{trip.length:.0f} m to the door, {trip.food_kg:.1f} kg of food at 75 °C, "
        f"{trip.ambient:.0f} °C outside"
    )
    print("\n".join(trip.log))
    print("arrived hot enough" if trip.arrived_hot else "arrived TOO COLD to hand over as hot food")


if __name__ == "__main__":
    main()
