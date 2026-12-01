"""Drive to a point: turn towards it, then approach while correcting the heading."""

from __future__ import annotations

import math
from dataclasses import dataclass

from simpo_carrier.kinematics import Pose, Twist, wrap_angle


@dataclass(frozen=True)
class GoTo:
    """A simple controller for open floor. It does not avoid obstacles."""

    tolerance: float = 0.03  # metres from the goal that count as arrived
    speed_gain: float = 1.0
    turn_gain: float = 2.5
    turn_in_place_above: float = 0.6  # radians of heading error beyond which it stops to turn

    def arrived(self, pose: Pose, goal: tuple[float, float]) -> bool:
        return math.hypot(goal[0] - pose.x, goal[1] - pose.y) <= self.tolerance

    def twist(self, pose: Pose, goal: tuple[float, float]) -> Twist:
        if self.arrived(pose, goal):
            return Twist()
        dx, dy = goal[0] - pose.x, goal[1] - pose.y
        error = wrap_angle(math.atan2(dy, dx) - pose.heading)
        if abs(error) > self.turn_in_place_above:
            return Twist(0.0, self.turn_gain * error)
        # Slow down when the goal is off to one side, so the path curves in smoothly.
        linear = self.speed_gain * math.hypot(dx, dy) * math.cos(error)
        return Twist(linear, self.turn_gain * error)
