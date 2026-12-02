"""Planning dimensions and masses of the Lifter, in metres and kilograms.

The robot faces +X, with its drive axle at x = -0.14 and the floor at z = 0, as in
hardware/robots/lifter/. Masses are estimates from typical parts, not weighed values:
weigh your own build and change them here.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Mass:
    """A lump of the robot: its mass and where its centre is."""

    name: str
    kg: float
    x: float
    z: float
    y: float = 0.0  # to the left of the centre line


@dataclass(frozen=True)
class LiftGeometry:
    """A drive base with a lift axis: where it stands, how far it lifts and what it weighs.

    The Lifter's values are the defaults. The Tender uses the same lift with its own.
    """

    # Where the robot touches the floor: drive wheels at the rear, casters at the leg tips.
    drive_x: float = -0.14
    drive_half_track: float = 0.2555
    caster_x: float = 0.87
    caster_half_track: float = 0.315
    rear_stop_x: float | None = None  # an anti-tip wheel behind the drive axle, if fitted

    # The lift axis. Heights are of the carriage's reference surface above the floor: for
    # the Lifter, the top of the forks.
    lift_min: float = 0.08
    lift_max: float = 1.62
    travel_height: float = 0.30  # forks are carried at or below this when driving
    load_x: float = 0.67  # centre of a tray sitting on the forks
    load_y: float = 0.0
    load_above: float = 0.10  # a tray with its crop

    rated_load: float = 6.0  # kg; a tray of leafy crops with its water drained

    # Everything that does not move with the forks.
    fixed: tuple[Mass, ...] = (
        Mass("drive base with battery", 17.0, -0.03, 0.17),
        Mass("legs, cross beam and casters", 2.5, 0.55, 0.07),
        Mass("mast, top bar and braces", 6.0, 0.25, 0.95),
        Mass("lift motor, gearbox and driver", 3.0, 0.33, 0.20),
    )
    carriage_kg: float = 2.5  # carriage and forks, which ride up and down
    carriage_x: float = 0.52
    carriage_y: float = 0.0
    carriage_above: float = 0.05


LIFTER = LiftGeometry()
