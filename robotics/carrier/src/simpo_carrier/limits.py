"""Speed and acceleration limits, so commands never jerk the robot or its load."""

from __future__ import annotations

from dataclasses import dataclass

from simpo_carrier.kinematics import Twist


def _step_towards(current: float, target: float, max_step: float) -> float:
    return current + max(-max_step, min(max_step, target - current))


@dataclass(frozen=True)
class Limits:
    max_linear: float = 0.8  # m/s
    max_angular: float = 1.5  # rad/s
    max_linear_accel: float = 0.6  # m/s^2
    max_angular_accel: float = 2.5  # rad/s^2

    def clamp(self, twist: Twist) -> Twist:
        return Twist(
            max(-self.max_linear, min(self.max_linear, twist.linear)),
            max(-self.max_angular, min(self.max_angular, twist.angular)),
        )

    def ramp(self, current: Twist, wanted: Twist, dt: float) -> Twist:
        """The velocity to use for the next `dt` seconds, moving from current towards wanted."""
        wanted = self.clamp(wanted)
        return Twist(
            _step_towards(current.linear, wanted.linear, self.max_linear_accel * dt),
            _step_towards(current.angular, wanted.angular, self.max_angular_accel * dt),
        )
