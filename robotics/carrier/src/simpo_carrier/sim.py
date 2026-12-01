"""A simple simulated Carrier: motors that take time to respond, and walls to bump into."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from simpo_carrier.base import CARRIER, Base
from simpo_carrier.kinematics import DiffDrive, Pose

MOTOR_LAG_S = 0.15  # time constant with which wheel speed follows its command
BODY_RADIUS = 0.38  # circle around the base used for hitting walls, metres


@dataclass
class SimulatedMotors:
    left_speed: float = 0.0
    right_speed: float = 0.0
    left_angle: float = 0.0
    right_angle: float = 0.0
    _target: tuple[float, float] = (0.0, 0.0)

    def set_wheel_speeds(self, left: float, right: float) -> None:
        self._target = (left, right)

    def wheel_angles(self) -> tuple[float, float]:
        return self.left_angle, self.right_angle

    def advance(self, dt: float) -> None:
        blend = 1 - math.exp(-dt / MOTOR_LAG_S)
        self.left_speed += (self._target[0] - self.left_speed) * blend
        self.right_speed += (self._target[1] - self.right_speed) * blend
        self.left_angle += self.left_speed * dt
        self.right_angle += self.right_speed * dt


@dataclass
class World:
    """A rectangular room, which keeps the robot's true position apart from its own estimate."""

    width: float = 6.0
    depth: float = 4.0
    drive: DiffDrive = CARRIER
    motors: SimulatedMotors = field(default_factory=SimulatedMotors)
    true_pose: Pose = field(default_factory=lambda: Pose(1.0, 1.0, 0.0))
    time: float = 0.0
    _angles: tuple[float, float] = (0.0, 0.0)

    def touching_wall(self) -> bool:
        p = self.true_pose
        return not (
            BODY_RADIUS <= p.x <= self.width - BODY_RADIUS
            and BODY_RADIUS <= p.y <= self.depth - BODY_RADIUS
        )

    def advance(self, dt: float) -> None:
        self.motors.advance(dt)
        left, right = self.motors.wheel_angles()
        moved = self.drive.advance(self.true_pose, left - self._angles[0], right - self._angles[1])
        self._angles = (left, right)
        # Walls stop the body but not the wheels, which slip, as they would in reality.
        self.true_pose = Pose(
            min(max(moved.x, BODY_RADIUS - 0.01), self.width - BODY_RADIUS + 0.01),
            min(max(moved.y, BODY_RADIUS - 0.01), self.depth - BODY_RADIUS + 0.01),
            moved.heading,
        )
        self.time += dt

    def base(self) -> Base:
        """A drive base wired to this world's motors, starting where the robot really is."""
        base = Base(self.motors, self.drive)
        base.pose = self.true_pose
        return base
