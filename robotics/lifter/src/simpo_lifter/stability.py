"""Will it tip over? Centre of mass, tipping margins and a safe driving speed.

The Lifter carries its load high, so the question that matters is what happens when it stops
dead: a bumper hit, an emergency stop, a wheel against a threshold. The robot then pivots
about the edge of its footprint, and tips if its speed is enough to carry its centre of mass
up and over that edge. This module works that out with rigid-body estimates. It ignores
floor slope, flexing of the mast, sloshing water and a load that slides on the forks, which
is why the speed it allows keeps a wide margin.

    uv run simpo-lifter-sim --stability
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from simpo_lifter.geometry import LIFTER, LiftGeometry

G = 9.81
SPEED_MARGIN = 4.0  # allowed speed is the estimated tipping speed divided by this
CREEP_SPEED = 0.10  # m/s; never slower than this, so the robot can always finish a move
SLOPE_LIMIT_DEG = 15.0  # refuse to lift if the robot would tip on a tilt smaller than this


@dataclass(frozen=True)
class Stability:
    """Tipping estimates for one fork height and load."""

    mass: float  # kg, robot and load
    cg_x: float
    cg_z: float
    forward_margin: float  # metres from the centre of mass to the front tipping edge
    backward_margin: float
    sideways_margin: float

    @property
    def smallest_margin(self) -> float:
        return min(self.forward_margin, self.backward_margin, self.sideways_margin)

    def tipping_angle_deg(self) -> float:
        """The tilt, in the worst direction, at which the robot falls over while standing."""
        return math.degrees(math.atan2(self.smallest_margin, self.cg_z))

    def tipping_speed(self) -> float:
        """Speed in m/s at which a dead stop would carry the robot over its worst edge."""
        margin = self.smallest_margin
        if margin <= 0:
            return 0.0
        rise = math.hypot(margin, self.cg_z) - self.cg_z
        return math.sqrt(2 * G * rise)


def assess(fork_height: float, load_kg: float, geometry: LiftGeometry = LIFTER) -> Stability:
    g = geometry
    lumps = [(m.kg, m.x, m.y, m.z) for m in g.fixed]
    lumps.append((g.carriage_kg, g.carriage_x, g.carriage_y, fork_height + g.carriage_above))
    if load_kg:
        lumps.append((load_kg, g.load_x, g.load_y, fork_height + g.load_above))
    mass = sum(lump[0] for lump in lumps)
    cg_x = sum(kg * x for kg, x, _, _ in lumps) / mass
    cg_y = sum(kg * y for kg, _, y, _ in lumps) / mass
    cg_z = sum(kg * z for kg, _, _, z in lumps) / mass

    # Each side edge runs from a drive wheel to the caster on the same side. The centre of
    # mass is nearer to one of them if anything is carried off-centre.
    ax, ay = g.drive_x, g.drive_half_track
    bx, by = g.caster_x, g.caster_half_track
    edge = math.hypot(bx - ax, by - ay)
    sideways = ((bx - ax) * (ay - abs(cg_y)) - (by - ay) * (ax - cg_x)) / edge
    return Stability(
        mass=mass,
        cg_x=cg_x,
        cg_z=cg_z,
        forward_margin=g.caster_x - cg_x,
        backward_margin=cg_x - (g.drive_x if g.rear_stop_x is None else g.rear_stop_x),
        sideways_margin=sideways,
    )


def may_lift(load_kg: float, to_height: float, geometry: LiftGeometry = LIFTER) -> str | None:
    """Why this load must not be raised to this height, or None if it may."""
    if load_kg > geometry.rated_load:
        return f"load {load_kg:.1f} kg is over the rated {geometry.rated_load:.1f} kg"
    if assess(to_height, load_kg, geometry).tipping_angle_deg() < SLOPE_LIMIT_DEG:
        return "the robot would be too easy to tip"
    return None


def drive_speed_limit(
    fork_height: float, load_kg: float, top_speed: float, geometry: LiftGeometry = LIFTER
) -> float:
    """The fastest the base may drive with the forks at this height, in m/s."""
    if fork_height > geometry.travel_height:
        return CREEP_SPEED  # forks up: only the short moves at a rack
    safe = assess(fork_height, load_kg, geometry).tipping_speed() / SPEED_MARGIN
    return max(CREEP_SPEED, min(top_speed, safe))


def print_table() -> None:
    g = LIFTER
    print("forks  load   mass  centre of mass   margin to edge (m)    tips at  dead stop")
    print("  (m)  (kg)   (kg)    x      z       front  back   side    (deg)    (m/s)")
    for height in (g.lift_min, g.travel_height, 0.5, 1.0, g.lift_max):
        for load in (0.0, g.rated_load):
            s = assess(height, load)
            print(
                f"{height:5.2f} {load:5.1f} {s.mass:6.1f} {s.cg_x:6.2f} {s.cg_z:6.2f}"
                f" {s.forward_margin:10.2f} {s.backward_margin:5.2f} {s.sideways_margin:6.2f}"
                f" {s.tipping_angle_deg():8.0f} {s.tipping_speed():8.2f}"
            )
