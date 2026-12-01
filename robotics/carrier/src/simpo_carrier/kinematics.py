"""Differential-drive geometry: wheel speeds, body motion and dead reckoning."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Twist:
    """Body velocity: forward speed in m/s and turn rate in rad/s (positive is left)."""

    linear: float = 0.0
    angular: float = 0.0


@dataclass(frozen=True)
class Pose:
    """Position in metres and heading in radians, in the frame the robot started in."""

    x: float = 0.0
    y: float = 0.0
    heading: float = 0.0


def wrap_angle(angle: float) -> float:
    """The same angle within -pi..pi."""
    return math.atan2(math.sin(angle), math.cos(angle))


@dataclass(frozen=True)
class DiffDrive:
    """A base with two driven wheels on one axle."""

    wheel_radius: float  # metres
    track: float  # distance between the two wheels' contact points, metres

    def wheel_speeds(self, twist: Twist) -> tuple[float, float]:
        """Left and right wheel speeds in rad/s that produce the given body velocity."""
        left = (twist.linear - twist.angular * self.track / 2) / self.wheel_radius
        right = (twist.linear + twist.angular * self.track / 2) / self.wheel_radius
        return left, right

    def twist(self, left: float, right: float) -> Twist:
        """Body velocity produced by the given wheel speeds in rad/s."""
        return Twist(
            linear=(left + right) * self.wheel_radius / 2,
            angular=(right - left) * self.wheel_radius / self.track,
        )

    def advance(self, pose: Pose, left_turn: float, right_turn: float) -> Pose:
        """The pose after the wheels have turned by the given angles, in radians.

        Treats the movement as one arc, which is exact for constant wheel speeds.
        """
        distance = (left_turn + right_turn) * self.wheel_radius / 2
        turn = (right_turn - left_turn) * self.wheel_radius / self.track
        if abs(turn) < 1e-9:
            dx = distance * math.cos(pose.heading)
            dy = distance * math.sin(pose.heading)
        else:
            radius = distance / turn
            dx = radius * (math.sin(pose.heading + turn) - math.sin(pose.heading))
            dy = -radius * (math.cos(pose.heading + turn) - math.cos(pose.heading))
        return Pose(pose.x + dx, pose.y + dy, wrap_angle(pose.heading + turn))
