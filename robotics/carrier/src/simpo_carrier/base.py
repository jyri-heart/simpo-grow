"""The control cycle of the drive base: command in, wheel speeds out, position tracked."""

from __future__ import annotations

from typing import Protocol

from simpo_carrier.kinematics import DiffDrive, Pose, Twist
from simpo_carrier.limits import Limits
from simpo_carrier.safety import Safety

# Planning values for the Carrier; see hardware/robots/carrier/README.md.
CARRIER = DiffDrive(wheel_radius=0.0825, track=0.511)


class Motors(Protocol):
    """What the base needs from its motor controller, real or simulated."""

    def set_wheel_speeds(self, left: float, right: float) -> None:
        """Command wheel speeds in rad/s."""

    def wheel_angles(self) -> tuple[float, float]:
        """Total rotation of each wheel so far, in radians."""


class Base:
    def __init__(
        self,
        motors: Motors,
        drive: DiffDrive = CARRIER,
        limits: Limits | None = None,
        safety: Safety | None = None,
    ) -> None:
        self.motors = motors
        self.drive = drive
        self.limits = limits or Limits()
        self.safety = safety or Safety()
        self.pose = Pose()
        self.velocity = Twist()  # what the base is currently commanding
        self._wanted = Twist()
        self._angles = motors.wheel_angles()

    def command(self, twist: Twist, now: float) -> None:
        """Ask for a body velocity. It is held only briefly, so keep sending it."""
        self._wanted = twist
        self.safety.command_received(now)

    def step(self, now: float, dt: float, estop: bool = False, bumper: bool = False) -> str | None:
        """Run one control cycle. Returns why the robot is stopped, or None if it may move."""
        left, right = self.motors.wheel_angles()
        self.pose = self.drive.advance(self.pose, left - self._angles[0], right - self._angles[1])
        self._angles = (left, right)

        self.safety.update(estop, bumper)
        reason = self.safety.stop_reason(now)
        if reason in ("emergency stop", "bumper"):
            self.velocity = Twist()  # stop at once, without a gentle ramp
        else:
            wanted = Twist() if reason else self._wanted
            self.velocity = self.limits.ramp(self.velocity, wanted, dt)
        self.motors.set_wheel_speeds(*self.drive.wheel_speeds(self.velocity))
        return reason
