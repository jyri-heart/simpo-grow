"""Decides whether the robot may move.

Stopping is automatic; starting again never is. After an emergency stop or a bumper hit the
robot stays stopped until someone resets it, even if the button is released or the obstacle
is gone. A command or fleet link that goes quiet only pauses the robot, and it carries on
when the signal returns.
"""

from __future__ import annotations

from dataclasses import dataclass

COMMAND_TIMEOUT_S = 0.5  # a velocity command older than this is ignored
FLEET_TIMEOUT_S = 5.0  # without word from the fleet manager for this long, pause


@dataclass
class Safety:
    latched: str | None = None  # why the robot is held stopped, until reset
    last_command_at: float | None = None
    last_fleet_at: float | None = None
    require_fleet: bool = False  # robots under a fleet manager pause when they lose it

    def command_received(self, now: float) -> None:
        self.last_command_at = now

    def fleet_heard(self, now: float) -> None:
        self.last_fleet_at = now

    def update(self, estop_pressed: bool, bumper_pressed: bool) -> None:
        """Feed in the latest switch readings. Call this every control cycle."""
        if estop_pressed:
            self.latched = "emergency stop"
        elif bumper_pressed and self.latched is None:
            self.latched = "bumper"

    def reset(self, estop_pressed: bool, bumper_pressed: bool) -> bool:
        """Clear a latched stop, if its cause is gone. Returns whether the robot is released."""
        if estop_pressed or bumper_pressed:
            return False
        self.latched = None
        return True

    def stop_reason(self, now: float) -> str | None:
        """Why the robot must not move right now, or None if it may."""
        if self.latched:
            return self.latched
        if self.last_command_at is None or now - self.last_command_at > COMMAND_TIMEOUT_S:
            return "no recent command"
        if self.require_fleet and (
            self.last_fleet_at is None or now - self.last_fleet_at > FLEET_TIMEOUT_S
        ):
            return "fleet manager not heard"
        return None
