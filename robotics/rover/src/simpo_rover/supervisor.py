"""Decides how fast the rover may go, and when it must stop and put its brakes on.

Stopping is automatic; starting again never is. After an emergency stop, a bump, a tilt, an
alarm from the lid or leaving its permitted area, the rover stays stopped with its brakes on
until a person resets it. Losing the link to its operator only pauses it.
"""

from __future__ import annotations

from dataclasses import dataclass

from simpo_rover.geometry import ROVER, Rover

LINK_TIMEOUT_S = 2.0  # without word from the operator's station for this long, pause
TILT_LIMIT_DEG = 15.0  # well inside the tipping estimates; beyond it something is wrong
STOP_WITHIN_M = 1.0  # the rover must always be able to stop in this distance
WET_GRIP = 0.4  # what the speed limit assumes of the ground


@dataclass
class Supervisor:
    rover: Rover = ROVER
    latched: str | None = None
    last_link_at: float | None = None

    def link_heard(self, now: float) -> None:
        self.last_link_at = now

    def update(
        self,
        estop: bool = False,
        bumper: bool = False,
        tilt_deg: float = 0.0,
        inside_area: bool = True,
        lid_alarm: str | None = None,
    ) -> None:
        """Feed in the latest readings. Call this every control cycle."""
        if estop:
            self.latched = "emergency stop"
        if self.latched:
            return
        if bumper:
            self.latched = "bumper"
        elif abs(tilt_deg) > TILT_LIMIT_DEG:
            self.latched = "tilted"
        elif not inside_area:
            self.latched = "outside its permitted area"
        elif lid_alarm:
            self.latched = lid_alarm

    def reset(self, estop: bool = False, bumper: bool = False) -> bool:
        """Clear a latched stop, by a person, if its cause is gone."""
        if estop or bumper:
            return False
        self.latched = None
        return True

    def stop_reason(self, now: float) -> str | None:
        if self.latched:
            return self.latched
        if self.last_link_at is None or now - self.last_link_at > LINK_TIMEOUT_S:
            return "no link to the operator"
        return None

    def speed_limit(self, now: float, load: float, downhill_deg: float = 0.0) -> float:
        """The fastest the rover may drive now, in m/s. Zero means brakes on."""
        if self.stop_reason(now):
            return 0.0
        return speed_for_slope(self.rover, load, downhill_deg)


def speed_for_slope(rover: Rover, load: float, downhill_deg: float, grip: float = WET_GRIP):
    """The speed from which the rover can stop within STOP_WITHIN_M on this downhill slope."""
    full = rover.stopping_distance(rover.top_speed, load, grip, max(downhill_deg, 0.0))
    if full <= STOP_WITHIN_M:
        return rover.top_speed
    if full == float("inf"):
        return 0.0
    return rover.top_speed * (STOP_WITHIN_M / full) ** 0.5
