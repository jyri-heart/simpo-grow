"""The lid: locked on the way, opened by the right person at the right door.

The rover carries one household's order per trip in v0, so there is one lid and one code.
The recipient gets a code with the message that the rover is outside, and types it on the
keypad.
"""

from __future__ import annotations

from dataclasses import dataclass

WAIT_S = 300.0  # how long the rover waits at a door before taking the food back
OPEN_S = 120.0  # how long the lid may stay open before the rover calls for help
MAX_TRIES = 3


@dataclass
class Lid:
    """What the lid lock does. Call `arrive`, then `key` and `step`, then `depart`."""

    code: str | None = None  # set while waiting at a door
    locked: bool = True
    open: bool = False
    tries: int = 0
    waited: float = 0.0
    opened_for: float = 0.0
    outcome: str | None = None  # "handed over", "nobody came", "locked out"
    alarm: str | None = None

    def arrive(self, code: str) -> None:
        self.code, self.tries, self.waited, self.opened_for = code, 0, 0.0, 0.0
        self.outcome = None

    def key(self, typed: str) -> bool:
        """A code typed on the keypad. Returns whether the lock opened."""
        if self.code is None or self.outcome in ("nobody came", "locked out"):
            return False
        if typed == self.code:
            self.locked = False
            return True
        self.tries += 1
        if self.tries >= MAX_TRIES:
            self.outcome = "locked out"
            self.locked = True
        return False

    def step(self, dt: float, lid_open: bool, moving: bool) -> None:
        """Feed in the lid switch every cycle."""
        if lid_open and self.locked:
            self.alarm = "lid forced open"
        if lid_open and moving:
            self.alarm = self.alarm or "lid open while moving"
        if self.code is None:
            self.open = lid_open
            return
        if lid_open:
            self.opened_for += dt
            if self.opened_for > OPEN_S:
                self.alarm = self.alarm or "lid left open"
        elif self.open and not self.locked:
            # Closed again after being opened with the code: the food has been taken.
            self.locked, self.outcome = True, "handed over"
        elif self.locked and self.outcome is None:
            self.waited += dt
            if self.waited > WAIT_S:
                self.outcome = "nobody came"
        self.open = lid_open

    def may_depart(self) -> str | None:
        """Why the rover must not drive off yet, or None if it may."""
        if self.open:
            return "the lid is open"
        if not self.locked:
            return "the lid is unlocked"
        if self.code is not None and self.outcome is None:
            return "still waiting for the recipient"
        return None

    def depart(self) -> None:
        self.code = None
