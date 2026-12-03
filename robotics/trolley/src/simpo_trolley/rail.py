"""Driving along the pipe rail: one number, how far along the row the trolley is.

On the rail there is nothing to steer. Both wheels turn at the same speed, the position is
counted from their rotation, and markers at known places along the row correct the count,
because a drum on a steel pipe slips. The far end of the pipes is a hard stop: the pipes
turn there. The trolley therefore keeps a margin from both ends by its own count, and has a
switch at each end of its chassis as the last line of defence.
"""

from __future__ import annotations

from simpo_carrier.base import Motors

from simpo_trolley.geometry import DRUM_R

MAX_SPEED = 0.30  # m/s
MAX_ACCEL = 0.25  # m/s^2
END_MARGIN = 0.75  # metres kept between the middle of the trolley and each end of the rail
ARRIVED_WITHIN = 0.005
MARKER_JUMP_LIMIT = 0.30  # a marker that disagrees with the count by more than this is a fault


class RailDrive:
    def __init__(self, motors: Motors, rail_length: float, drum_radius: float = DRUM_R) -> None:
        self.motors = motors
        self.rail_length = rail_length
        self.drum_radius = drum_radius
        self.position = 0.0  # estimated distance from the start of the rail, metres
        self.speed = 0.0  # what is being commanded, m/s
        self.speed_limit = MAX_SPEED
        self.located = False  # the count is trusted only after a marker has been seen
        self.fault: str | None = None
        self._target: float | None = None
        self._angle = sum(motors.wheel_angles()) / 2

    @property
    def busy(self) -> bool:
        return self._target is not None

    def go_to(self, position: float) -> str | None:
        """Start moving to a position along the rail. Returns why not, or None if started."""
        if self.fault:
            return self.fault
        if not self.located:
            return "position on the rail is not known"
        low, high = END_MARGIN, self.rail_length - END_MARGIN
        if not low <= position <= high:
            return f"position {position:.2f} m is outside {low:.2f} to {high:.2f} m"
        self._target = position
        return None

    def marker_seen(self, at: float) -> None:
        """A marker whose place along the rail is known has just been passed."""
        if self.located and abs(at - self.position) > MARKER_JUMP_LIMIT:
            self._stop(f"marker at {at:.1f} m disagrees with the count by too much")
            return
        self.position = at
        self.located = True

    def reset(self) -> None:
        """Clear a fault. The trolley must see a marker again before it will move."""
        self.fault = None
        self.located = False

    def step(self, dt: float, end_switch: bool = False, estop: bool = False) -> str | None:
        """Run one control cycle. Returns the fault holding the trolley, or None."""
        angle = sum(self.motors.wheel_angles()) / 2
        self.position += (angle - self._angle) * self.drum_radius
        self._angle = angle
        if estop:
            self._stop("emergency stop")
        elif end_switch:
            self._stop("end of rail switch")
        elif self._target is not None:
            self._move(dt)
        else:
            self.speed = 0.0
        turn = self.speed / self.drum_radius
        self.motors.set_wheel_speeds(turn, turn)
        return self.fault

    def _stop(self, fault: str) -> None:
        self.fault = self.fault or fault
        self.located = False
        self._target = None
        self.speed = 0.0

    def _move(self, dt: float) -> None:
        remaining = self._target - self.position
        if abs(remaining) <= ARRIVED_WITHIN and abs(self.speed) <= MAX_ACCEL * dt:
            self._target = None
            self.speed = 0.0
            return
        can_stop_from = (2 * MAX_ACCEL * abs(remaining)) ** 0.5
        wanted = min(self.speed_limit, can_stop_from) * (1 if remaining > 0 else -1)
        self.speed += max(-MAX_ACCEL * dt, min(MAX_ACCEL * dt, wanted - self.speed))
