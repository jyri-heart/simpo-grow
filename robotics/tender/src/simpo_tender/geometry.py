"""Planning dimensions of the Tender and of the prototype shelf it works at, in metres.

The robot faces +X with +Y to its left and the floor at z = 0. It works side-on: it drives
along the shelf and the arm reaches out to its left. Masses are estimates, not weighed
values. Shelf dimensions follow hardware/prototype-shelf/dimensions.py.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from simpo_lifter.geometry import LiftGeometry, Mass

ARM_Y = 0.12  # the arm's turntable axis is this far left of the robot's centre line
ARM_X = 0.01
ROBOT_HALF_WIDTH = 0.28  # over the drive wheels

# The lift column. Heights are of the plate the arm stands on.
TENDER = LiftGeometry(
    caster_x=0.20,
    caster_half_track=0.14,
    rear_stop_x=-0.27,  # without it the tall column makes the robot easy to tip backwards
    lift_min=0.42,
    lift_max=1.36,
    travel_height=0.50,
    load_x=ARM_X,
    load_y=ARM_Y + 0.25,  # a pot held out towards the shelf
    load_above=0.12,
    rated_load=0.15,  # kg; one seedling in its pot. To be measured on the arm
    fixed=(
        Mass("drive base with battery", 17.0, -0.03, 0.17),
        Mass("column, lift drive and foot", 5.0, -0.02, 0.70),
    ),
    carriage_kg=2.6,  # carriage, boom, arm and a full pot rack
    carriage_x=ARM_X,
    carriage_y=0.10,
    carriage_above=0.06,
)


@dataclass(frozen=True)
class Seat:
    """A place a pot can sit, as the arm sees it: which way to turn and how far to reach."""

    name: str
    pan: float  # turntable angle, radians anticlockwise from straight ahead
    out: float  # distance from the turntable axis to the pot's grip tab
    height: float  # of the grip tab; above the floor, or above the arm's plate for the rack
    on_robot: bool = False


# The rack on the carriage: three pots around the arm, on the side away from the shelf. The
# angles keep the pots over the robot and the arm's path clear of the column.
RACK_OUT, RACK_TAB_HEIGHT = 0.30, 0.08
RACK = tuple(
    Seat(f"rack {i + 1}", math.radians(pan), RACK_OUT, RACK_TAB_HEIGHT, on_robot=True)
    for i, pan in enumerate((-35, -60, 205))
)

# The prototype shelf.
SHELF_GAP = 0.05  # between the robot's wheels and the front of the shelf
TIER_DECKS = (0.70, 1.20)
ROW_DEPTHS = (0.13, 0.32)  # channel centre lines, measured in from the front of the shelf
CHANNEL_TOP_ABOVE_DECK = 0.10  # mean of the sloping channel's top surface
TAB_ABOVE_CHANNEL = 0.035  # the grip tab of a pot collar stands this far above the channel
TAB_TOWARDS_AISLE = 0.045  # and this far from the pot's centre, on the aisle side
SITE_PITCH, SITES = 0.16, 6


def shelf_seat(tier: int, row: int) -> Seat:
    """The seat of a pot in the given tier and row, with the robot stopped level with it."""
    out = ROBOT_HALF_WIDTH + SHELF_GAP + ROW_DEPTHS[row] - TAB_TOWARDS_AISLE - ARM_Y
    height = TIER_DECKS[tier] + CHANNEL_TOP_ABOVE_DECK + TAB_ABOVE_CHANNEL
    names = ("lower", "upper"), ("near", "far")
    return Seat(f"{names[0][tier]} tier, {names[1][row]} row", math.radians(90), out, height)
