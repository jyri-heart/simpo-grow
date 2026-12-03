"""Planning dimensions and masses of the rail trolley, in metres and kilograms.

The trolley faces +X along the rail with the floor at z = 0. It stands on different points
in its two modes: on the floor, on the tyres of its hub motors and two casters; on the rail,
on drums beside those tyres and two rollers at the front, which lifts it by RAIL_RISE.
Masses are estimates, not weighed values. The pipe rail follows
hardware/site-concept/dimensions.py.
"""

from __future__ import annotations

import math
from dataclasses import replace

from simpo_lifter.geometry import LiftGeometry, Mass

PIPE_D, PIPE_GAUGE, PIPE_H = 0.051, 0.55, 0.12
PIPE_TOP = PIPE_H + PIPE_D / 2
PIPE_SUPPORT_TOP = PIPE_H - PIPE_D / 2  # the brackets that carry the pipes reach this high

TYRE_R = 0.0825  # hub motor tyre, which drives on the floor
DRUM_R = 0.05  # drum bolted to the same wheel, which drives on the pipe
ROLLER_R = 0.04  # free rollers at the front
RAIL_RISE = PIPE_TOP + DRUM_R - TYRE_R  # how far the trolley is lifted when it is on the rail

AXLE_X, ROLLER_X, CASTER_X = -0.40, 0.40, 0.30
TYRE_HALF_TRACK, CASTER_HALF_TRACK = 0.215, 0.12
MAST_Y = 0.0

# Heights are of the tool plate on the mast's carriage, above the floor, with the trolley
# standing on the floor. On the rail everything is RAIL_RISE higher.
ON_FLOOR = LiftGeometry(
    drive_x=AXLE_X,
    drive_half_track=TYRE_HALF_TRACK,
    caster_x=CASTER_X,
    caster_half_track=CASTER_HALF_TRACK,
    lift_min=0.50,
    lift_max=2.30,
    travel_height=0.60,
    load_x=0.10,
    load_y=0.0,
    load_above=0.10,
    rated_load=2.0,  # kg on the tool plate: a camera head, or a small arm
    fixed=(
        Mass("chassis, hub motors and wheels", 17.0, -0.10, 0.12),
        Mass("battery and electronics", 5.0, -0.25, 0.20),
        Mass("mast, top bar and braces", 8.0, 0.0, 1.20),
        Mass("lift motor, gearbox and driver", 3.0, -0.08, 0.33),
    ),
    carriage_kg=2.5,
    carriage_x=0.06,
    carriage_above=0.0,
)

ON_RAIL = replace(
    ON_FLOOR,
    drive_half_track=PIPE_GAUGE / 2,
    caster_x=ROLLER_X,
    caster_half_track=PIPE_GAUGE / 2,
    fixed=tuple(replace(m, z=m.z + RAIL_RISE) for m in ON_FLOOR.fixed),
    lift_min=ON_FLOOR.lift_min + RAIL_RISE,
    lift_max=ON_FLOOR.lift_max + RAIL_RISE,
    travel_height=ON_FLOOR.travel_height + RAIL_RISE,
)


GUIDE_H = 2.9  # underside of the overhead guide channel above the floor
GUIDE_W, GUIDE_ROLLER_D = 0.06, 0.05
GUIDE_ROLLER_Z = GUIDE_H + 0.018  # the roller's middle: a 30 mm roller, 3 mm above the edge
GUIDE_RATED_N = 300.0  # sideways force the roller post and the hangers are meant to take


def guide_play() -> float:
    """How far the mast top can move sideways before the roller touches the channel."""
    return (GUIDE_W - GUIDE_ROLLER_D) / 2


def lean_in_guide_deg() -> float:
    """The most the trolley can lean sideways while its roller is in the channel."""
    return math.degrees(math.atan2(guide_play(), GUIDE_ROLLER_Z - PIPE_TOP))


def guide_force(
    push_n: float, push_height: float, lean_deg: float = 0.0, mass: float = 0.0, cg_z: float = 0.0
) -> float:
    """Sideways force on the guide roller, in newtons, when it alone keeps the trolley up.

    The worst case: the trolley balances on one pipe, so its own weight gives no help.
    `push_n` acts sideways at `push_height` above the floor; a trolley of `mass` whose
    centre of mass is at `cg_z` and which leans `lean_deg` adds its own overturning moment.
    """
    arm = GUIDE_ROLLER_Z - PIPE_TOP
    moment = push_n * (push_height - PIPE_TOP)
    moment += mass * 9.81 * (cg_z - PIPE_TOP) * math.sin(math.radians(lean_deg))
    return moment / arm


def tyre_clearance_over_supports() -> float:
    """Room between the hanging tyres and the pipe supports when the trolley is on the rail."""
    return RAIL_RISE - PIPE_SUPPORT_TOP
