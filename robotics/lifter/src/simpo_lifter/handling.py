"""Picking up and putting down a tray: the sequence of lift and drive moves.

A tray rests on two supports with room for the forks underneath. The robot stands square in
front of them with its forks outside, and every move from there is either straight ahead,
straight back, or up and down. Getting it to that starting point is navigation's job.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from simpo_carrier.base import Base
from simpo_carrier.kinematics import Twist

from simpo_lifter.geometry import LIFTER
from simpo_lifter.lift import Lift
from simpo_lifter.stability import drive_speed_limit

UNDER = 0.04  # forks enter this far below the tray's underside
CLEAR = 0.03  # and carry it this far above its supports
REACH = 0.62  # how far the robot drives in, metres
DRIVE_WITHIN = 0.005


@dataclass(frozen=True)
class Move:
    kind: str  # "lift" or "drive"
    amount: float  # height in metres for a lift, signed distance for a drive
    load_kg: float  # what is on the forks during this move


def pick(support_height: float, load_kg: float) -> list[Move]:
    """Take a tray of the given weight off supports at the given height."""
    return [
        Move("lift", support_height - UNDER, 0.0),
        Move("drive", REACH, 0.0),
        Move("lift", support_height + CLEAR, load_kg),
        Move("drive", -REACH, load_kg),
        Move("lift", LIFTER.travel_height, load_kg),
    ]


def place(support_height: float, load_kg: float) -> list[Move]:
    """Put the tray on the forks onto supports at the given height."""
    return [
        Move("lift", support_height + CLEAR, load_kg),
        Move("drive", REACH, load_kg),
        Move("lift", support_height - UNDER, load_kg),
        Move("drive", -REACH, 0.0),
        Move("lift", LIFTER.travel_height, 0.0),
    ]


class Handler:
    """Runs a list of moves, one control cycle at a time."""

    def __init__(self, base: Base, lift: Lift, moves: list[Move]) -> None:
        self.base = base
        self.lift = lift
        self.moves = list(moves)
        self.failed: str | None = None
        self._top_speed = base.limits.max_linear
        self._started = False
        self._from = base.pose

    @property
    def done(self) -> bool:
        return not self.moves and not self.failed

    @property
    def load_kg(self) -> float:
        return self.moves[0].load_kg if self.moves else 0.0

    def step(self, now: float) -> None:
        """Decide what the base and lift should do next. Call before stepping them."""
        if self.failed or not self.moves:
            return
        if self.lift.fault:
            self.failed = self.lift.fault
            return
        move = self.moves[0]
        # The base is only ever allowed the speed that is safe for where the forks are now.
        limit = drive_speed_limit(self.lift.height, move.load_kg, self._top_speed)
        self.base.limits = replace(self.base.limits, max_linear=limit)
        if move.kind == "lift":
            self._lift(move)
        else:
            self._drive(move, now)

    def _lift(self, move: Move) -> None:
        if not self._started:
            refusal = self.lift.go_to(move.amount, move.load_kg)
            if refusal:
                self.failed = refusal
                return
            self._started = True
        elif not self.lift.busy:
            self._next()

    def _drive(self, move: Move, now: float) -> None:
        if not self._started:
            self._from = self.base.pose
            self._started = True
        pose, start = self.base.pose, self._from
        along = (pose.x - start.x) * math.cos(start.heading) + (pose.y - start.y) * math.sin(
            start.heading
        )
        remaining = move.amount - along
        if abs(remaining) <= DRIVE_WITHIN:
            self.base.command(Twist(), now)
            if abs(self.base.velocity.linear) < 0.005:
                self._next()
            return
        self.base.command(Twist(2.0 * remaining, 0.0), now)

    def _next(self) -> None:
        self.moves.pop(0)
        self._started = False
