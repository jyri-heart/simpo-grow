"""Planning dimensions and masses of the delivery rover, and what slopes do to it.

The rover faces +X with the ground at z = 0. It stands on two driven wheels at the front,
which are also the only wheels with brakes, and two swivel casters at the rear. Masses are
estimates, not weighed values.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from simpo_rover.rules import Spec

G = 9.81


@dataclass(frozen=True)
class Mass:
    name: str
    kg: float
    x: float
    z: float


@dataclass(frozen=True)
class Rover:
    length: float = 0.72
    width: float = 0.64
    height: float = 0.57  # without the flag rod
    wheel_radius: float = 0.127  # 10 inch hub motors with air-filled tyres
    drive_x: float = 0.20
    drive_half_track: float = 0.28
    caster_x: float = -0.24
    caster_half_track: float = 0.19
    top_speed: float = 1.5  # m/s, set in software; under the 6 km/h line of the rules
    motor_power: float = 700.0  # W: two motors rated 350 W each. Read the rating plate
    brake_force: float = 0.35  # what the brakes can hold back, as a share of the laden weight
    rated_load: float = 10.0  # kg of food and packaging in the box
    load_x: float = 0.0
    load_z: float = 0.37
    fixed: tuple[Mass, ...] = (
        Mass("two hub motors with tyres", 8.0, 0.20, 0.127),
        Mass("frame and panels", 8.0, 0.0, 0.28),
        Mass("battery", 3.0, 0.19, 0.145),
        Mass("electronics, brakes, lights", 3.5, 0.05, 0.17),
        Mass("casters", 2.4, -0.24, 0.09),
        Mass("insulated box, lid frame and lock", 3.0, 0.0, 0.42),
    )

    @property
    def wheelbase(self) -> float:
        return self.drive_x - self.caster_x

    def masses(self, load: float) -> tuple[Mass, ...]:
        return (*self.fixed, Mass("load", load, self.load_x, self.load_z))

    def mass(self, load: float) -> float:
        return sum(m.kg for m in self.masses(load))

    def centre_of_mass(self, load: float) -> tuple[float, float]:
        """(x, z) of the centre of mass."""
        total = self.mass(load)
        return (
            sum(m.kg * m.x for m in self.masses(load)) / total,
            sum(m.kg * m.z for m in self.masses(load)) / total,
        )

    def front_share(self, load: float) -> float:
        """Share of the weight on the driven, braked front wheels, on level ground."""
        x, _ = self.centre_of_mass(load)
        return (x - self.caster_x) / self.wheelbase

    def tipping_angles(self, load: float) -> dict[str, float]:
        """Slope, in degrees, at which a standing rover would tip in each direction."""
        x, z = self.centre_of_mass(load)
        return {
            "nose down": math.degrees(math.atan((self.drive_x - x) / z)),
            "nose up": math.degrees(math.atan((x - self.caster_x) / z)),
            # Sideways it tips over the line from a front wheel to the caster behind it.
            "sideways": math.degrees(math.atan(self._side_margin(x) / z)),
        }

    def _side_margin(self, x: float) -> float:
        ax, ay = self.drive_x, self.drive_half_track
        bx, by = self.caster_x, self.caster_half_track
        # distance from the centre of mass (x, 0) to the line through the two contact points
        return abs((by - ay) * (x - ax) + (bx - ax) * ay) / math.hypot(bx - ax, by - ay)

    def holding_slope(self, load: float, grip: float, heading: str) -> float:
        """Steepest slope, in degrees, on which the front brakes hold the rover still.

        `grip` is the friction between tyre and ground: about 0.7 on dry asphalt, 0.4 wet,
        0.1 on ice. `heading` is "uphill" or "downhill", the way the rover faces. Facing
        uphill is worse: the slope takes weight off the front wheels, which are the only
        ones that brake or drive.
        """
        x, z = self.centre_of_mass(load)
        lever = x - self.caster_x
        if heading == "uphill":
            tangent = grip * lever / (self.wheelbase + grip * z)
        elif heading == "downhill":
            tangent = grip * lever / max(self.wheelbase - grip * z, 1e-9)
        else:
            raise ValueError(heading)
        return math.degrees(min(math.atan(tangent), math.asin(self.brake_force)))

    def nose_over_braking(self, load: float, downhill_deg: float = 0.0) -> float:
        """Deceleration, in m/s², at which braking would lift the casters off the ground.

        The brakes are at the front and the rover is short, so it can pitch over them. The
        brakes are made too weak to do it: see `brake_force`.
        """
        x, z = self.centre_of_mass(load)
        slope = math.radians(downhill_deg)
        return G * ((self.drive_x - x) * math.cos(slope) / z - math.sin(slope))

    def stopping_distance(
        self, speed: float, load: float, grip: float, slope_deg: float = 0.0
    ) -> float:
        """Metres to stop from `speed` when driving down a slope of `slope_deg`, brakes full on.

        Infinite if the brakes cannot overcome the slope at all.
        """
        x, z = self.centre_of_mass(load)
        slope = math.radians(slope_deg)
        lever = x - self.caster_x
        # Braking and the slope both move weight onto the front wheels; solve for the
        # deceleration a, along the slope, with the front wheels at the limit of grip.
        # a = grip * g * (lever*cos + z*sin) / (wheelbase - grip*z) - g*sin
        front = (lever * math.cos(slope) + z * math.sin(slope)) / (self.wheelbase - grip * z)
        decel = G * (min(grip * front, self.brake_force) - math.sin(slope))
        if decel <= 0:
            return math.inf
        return speed * speed / (2 * decel)

    def spec(self, load: float | None = None) -> Spec:
        return Spec(
            length=self.length,
            width=self.width,
            height=self.height,
            mass_with_load=self.mass(self.rated_load if load is None else load),
            top_speed=self.top_speed,
            motor_power=self.motor_power,
            brakes_on_front_wheels=True,
            holds_still_without_power=True,  # by the spring-applied parking brakes, if they work
            reverses=True,
            lights_front_and_rear=True,
            reflectors_front_side_rear=True,
            sound_signal=True,
        )


ROVER = Rover()
