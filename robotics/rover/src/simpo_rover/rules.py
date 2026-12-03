"""The Finnish limits for a light automated goods carrier, and a check against them.

Taken on 3 December 2026 from the Finnish Transport and Communications Agency's page on
vehicle categories (updated 23 January 2025), which summarises the Vehicles Act, section
29 a, the Road Traffic Act and the agency's regulation in force since 1 January 2024. The
acts and the regulation themselves have not been read. Other countries differ. Check the
current texts, and ask the agency, before a rover goes anywhere near a public path.
"""

from __future__ import annotations

from dataclasses import dataclass

MAX_LENGTH, MAX_WIDTH, MAX_HEIGHT = 0.80, 0.65, 0.80  # m, without a flexible flag rod
MAX_SPEED = 15 / 3.6  # m/s
WALKING_SPEED = 6 / 3.6  # m/s: the line between the two mass limits
MAX_MASS_WALKING, MAX_MASS_FASTER = 70.0, 35.0  # kg; taken here as the mass with its load
MAX_MOTOR_POWER = 1000.0  # W, continuous rated, all motors together


@dataclass(frozen=True)
class Spec:
    """What a rover is, as far as these rules care."""

    length: float
    width: float
    height: float
    mass_with_load: float
    top_speed: float
    motor_power: float
    brakes_on_front_wheels: bool
    holds_still_without_power: bool
    reverses: bool
    lights_front_and_rear: bool
    reflectors_front_side_rear: bool
    sound_signal: bool


def violations(spec: Spec) -> list[str]:
    """Every limit this rover breaks. An empty list means only that none of these is broken."""
    found = []
    for name, value, limit in (
        ("length", spec.length, MAX_LENGTH),
        ("width", spec.width, MAX_WIDTH),
        ("height", spec.height, MAX_HEIGHT),
    ):
        if value > limit:
            found.append(f"{name} {value:.2f} m is over {limit:.2f} m")
    if spec.top_speed > MAX_SPEED:
        found.append(f"top speed {spec.top_speed * 3.6:.1f} km/h is over 15 km/h")
    mass_limit = MAX_MASS_WALKING if spec.top_speed <= WALKING_SPEED else MAX_MASS_FASTER
    if spec.mass_with_load > mass_limit:
        found.append(
            f"mass {spec.mass_with_load:.0f} kg is over {mass_limit:.0f} kg "
            f"for a top speed of {spec.top_speed * 3.6:.1f} km/h"
        )
    if spec.motor_power > MAX_MOTOR_POWER:
        found.append(f"motor power {spec.motor_power:.0f} W is over 1000 W")
    for ok, text in (
        (spec.brakes_on_front_wheels, "brakes must not act on the rear wheels only"),
        (spec.holds_still_without_power, "it must stop and stay still after a fault"),
        (spec.reverses, "it must be able to reverse"),
        (spec.lights_front_and_rear, "it needs a white light in front and a red one behind"),
        (spec.reflectors_front_side_rear, "it needs reflectors in front, on the sides and behind"),
        (spec.sound_signal, "it needs a sound signal"),
    ):
        if not ok:
            found.append(text)
    return found
