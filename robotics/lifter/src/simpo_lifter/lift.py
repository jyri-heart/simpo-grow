"""The lift axis: a stepper motor that raises the forks along the mast.

The motor has no position sensor. The controller counts the steps it sends and trusts them
only after it has found the bottom switch, so the lift refuses to go anywhere until it has
been homed, and must be homed again after anything that could have made it lose steps.
"""

from __future__ import annotations

from typing import Protocol

from simpo_lifter.geometry import LIFTER, LifterGeometry
from simpo_lifter.stability import may_lift

# 200 full steps, 8 microsteps, a 10:1 gearbox and a 20-tooth pulley for 5 mm pitch belt.
STEPS_PER_METRE = 200 * 8 * 10 / (20 * 0.005)
MAX_SPEED = 0.10  # m/s
MAX_ACCEL = 0.20  # m/s^2
HOMING_SPEED = 0.03
ARRIVED_WITHIN = 0.001  # metres
SWITCH_TOLERANCE = 0.02  # the bottom switch closing this far above the bottom means lost steps


class LiftMotor(Protocol):
    """What the lift needs from its motor driver, real or simulated."""

    def set_speed(self, steps_per_s: float) -> None:
        """Send steps at this rate; positive raises the forks."""

    def steps_sent(self) -> float:
        """Net steps sent so far."""


class Lift:
    def __init__(self, motor: LiftMotor, geometry: LifterGeometry = LIFTER) -> None:
        self.motor = motor
        self.geometry = geometry
        self.homed = False
        self.fault: str | None = None  # why the lift is held stopped, until reset
        self.speed = 0.0  # m/s, what is being commanded now
        self._homing = False
        self._target: float | None = None
        self._zero_steps = 0.0  # step count at which the forks are at their lowest

    @property
    def height(self) -> float:
        """Estimated height of the forks' top surface above the floor. Trust it only if homed."""
        return (
            self.geometry.fork_min + (self.motor.steps_sent() - self._zero_steps) / STEPS_PER_METRE
        )

    @property
    def busy(self) -> bool:
        return self._homing or self._target is not None

    def home(self) -> str | None:
        """Start lowering slowly to the bottom switch. Returns why not, or None if started."""
        if self.fault:
            return self.fault
        self.homed = False
        self._homing = True
        self._target = None
        return None

    def go_to(self, height: float, load_kg: float = 0.0) -> str | None:
        """Start moving the forks to a height. Returns why not, or None if started."""
        g = self.geometry
        if self.fault:
            return self.fault
        if not self.homed:
            return "lift is not homed"
        if not g.fork_min <= height <= g.fork_max:
            return f"height {height:.2f} m is outside {g.fork_min:.2f} to {g.fork_max:.2f} m"
        if height > self.height:
            refusal = may_lift(load_kg, height, g)
            if refusal:
                return refusal
        self._target = height
        return None

    def reset(self) -> None:
        """Clear a fault. The lift must then be homed before it will move."""
        self.fault = None
        self.homed = False

    def step(self, dt: float, bottom_switch: bool, top_switch: bool = False, estop: bool = False):
        """Run one control cycle. Returns the fault holding the lift, or None."""
        if estop:
            self._stop("emergency stop")
        elif top_switch and self.speed >= 0 and not self.fault:
            self._stop("top limit switch")
        elif self._homing:
            self._home_step(bottom_switch)
        elif (
            bottom_switch and self.homed and self.height > self.geometry.fork_min + SWITCH_TOLERANCE
        ):
            self._stop("lift position lost")
        elif self._target is not None:
            self._move_step(dt)
        else:
            self.speed = 0.0
        self.motor.set_speed(self.speed * STEPS_PER_METRE)
        return self.fault

    def _stop(self, fault: str) -> None:
        # Stop at once. The gearbox holds the load; the step count can no longer be trusted.
        self.fault = fault
        self.homed = False
        self._homing = False
        self._target = None
        self.speed = 0.0

    def _home_step(self, bottom_switch: bool) -> None:
        if bottom_switch:
            self._zero_steps = self.motor.steps_sent()
            self.homed = True
            self._homing = False
            self.speed = 0.0
        else:
            self.speed = -HOMING_SPEED

    def _move_step(self, dt: float) -> None:
        remaining = self._target - self.height
        if abs(remaining) <= ARRIVED_WITHIN and abs(self.speed) <= MAX_ACCEL * dt:
            self._target = None
            self.speed = 0.0
            return
        # The fastest speed from which the lift can still stop within the distance left.
        can_stop_from = (2 * MAX_ACCEL * abs(remaining)) ** 0.5
        wanted = min(MAX_SPEED, can_stop_from) * (1 if remaining > 0 else -1)
        change = max(-MAX_ACCEL * dt, min(MAX_ACCEL * dt, wanted - self.speed))
        self.speed += change
