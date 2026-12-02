"""Moving a pot between a growing channel and the rack: the sequence of moves.

Every pot wears a collar with a tab that the gripper pinches from the side, with the hand
level. A pot comes out of its hole straight up and goes in straight down. At the shelf the
column does that vertical move, because the arm is near the end of its reach there; at the
rack, which rides on the same carriage as the arm, the arm does it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from simpo_lifter.geometry import LiftGeometry
from simpo_lifter.lift import Lift

from simpo_tender.arm import ARM, Arm, Joints
from simpo_tender.geometry import TENDER, Seat

SHOULDER_ABOVE_TAB = 0.03  # the column is set so the shoulder is this far above the tab
STAND_OFF = 0.06  # the gripper stops this far short of a tab before moving in
LIFT_OUT = 0.07  # a pot is raised this far before it is moved sideways
FOLDED = (0.24, 0.18)  # where the hand rests, out and up from the arm's plate
HAND_SPEED = 0.05  # m/s
PAN_SPEED = 1.0  # rad/s
ARRIVED = math.radians(1.5)


class Unreachable(Exception):
    pass


@dataclass(frozen=True)
class Move:
    kind: str  # "column", "pan", "hand" or "grip"
    a: float = 0.0  # column height; pan angle; hand distance out; 1 to close the gripper
    b: float = 0.0  # hand height above the arm's plate


def column_height_for(seat: Seat, lift: LiftGeometry = TENDER, arm: Arm = ARM) -> float:
    """Where the column should stand to work at a seat on the shelf."""
    wanted = seat.height + SHOULDER_ABOVE_TAB - arm.shoulder_height
    if not lift.lift_min <= wanted <= lift.lift_max - LIFT_OUT:
        raise Unreachable(f"{seat.name}: at {seat.height:.2f} m it is outside the column's travel")
    return wanted


def check(seat: Seat, lift: LiftGeometry = TENDER, arm: Arm = ARM) -> None:
    """Raise Unreachable, with the reason, if the arm cannot work at this seat."""
    up = seat.height if seat.on_robot else seat.height - column_height_for(seat, lift, arm)
    heights = (up, up + LIFT_OUT) if seat.on_robot else (up,)
    for out in (seat.out, seat.out - STAND_OFF):
        for height in heights:
            if arm.joints_for(out, height) is None:
                raise Unreachable(
                    f"{seat.name}: {out:.2f} m out is beyond the arm's working reach"
                    if out > arm.working_reach - 0.05
                    else f"{seat.name}: the arm cannot fold to {out:.2f} m out"
                )


def _visit(seat: Seat, closing: bool, lift: LiftGeometry, arm: Arm) -> list[Move]:
    """Go to a seat and either take the pot there (closing) or leave the held pot there."""
    check(seat, lift, arm)
    grip = Move("grip", 1.0 if closing else 0.0)
    if seat.on_robot:
        up, above = seat.height, seat.height + LIFT_OUT
        if closing:  # come in level with the tab, grip, lift out with the arm
            return [
                Move("pan", seat.pan),
                Move("hand", seat.out - STAND_OFF, up),
                Move("hand", seat.out, up),
                grip,
                Move("hand", seat.out, above),
                Move("hand", *FOLDED),
            ]
        return [  # arrive above the seat, lower the pot in with the arm, let go, back away
            Move("pan", seat.pan),
            Move("hand", seat.out, above),
            Move("hand", seat.out, up),
            grip,
            Move("hand", seat.out - STAND_OFF, up),
            Move("hand", *FOLDED),
        ]
    column = column_height_for(seat, lift, arm)
    up = seat.height - column
    if closing:
        return [
            Move("column", column),
            Move("pan", seat.pan),
            Move("hand", seat.out - STAND_OFF, up),
            Move("hand", seat.out, up),
            grip,
            Move("column", column + LIFT_OUT),
            Move("hand", *FOLDED),
        ]
    return [
        Move("column", column + LIFT_OUT),
        Move("pan", seat.pan),
        Move("hand", seat.out, up),
        Move("column", column),
        grip,
        Move("hand", seat.out - STAND_OFF, up),
        Move("hand", *FOLDED),
    ]


def transfer(source: Seat, target: Seat, lift: LiftGeometry = TENDER, arm: Arm = ARM) -> list[Move]:
    """Take the pot at one seat and put it down at another."""
    return [
        Move("grip", 0.0),
        *_visit(source, True, lift, arm),
        *_visit(target, False, lift, arm),
    ]


class ArmController:
    """Turns moves into joint targets, one control cycle at a time.

    The hand travels in straight lines at a steady speed with the gripper level. The
    controller only commands; `pan`, `joints` and `closed` are what it wants the servos to do.
    """

    def __init__(self, lift: Lift, arm: Arm = ARM) -> None:
        self.lift = lift
        self.arm = arm
        self.pan = 0.0
        self.hand = FOLDED  # commanded position of the fingertips, out and up
        self.joints: Joints = arm.joints_for(*FOLDED)
        self.closed = False
        self.moves: list[Move] = []
        self.failed: str | None = None
        self._started = False
        self._wait = 0.0

    @property
    def done(self) -> bool:
        return not self.moves and not self.failed

    def start(self, moves: list[Move]) -> None:
        self.moves = list(moves)
        self.failed = None
        self._started = False

    def step(self, dt: float, servos_at: tuple[float, Joints]) -> None:
        """Advance the current move. `servos_at` is where the pan and arm servos really are."""
        if self.failed or not self.moves:
            return
        if self.lift.fault:
            self.failed = self.lift.fault
            return
        move = self.moves[0]
        if move.kind == "column":
            if not self._started:
                load = self.lift.geometry.rated_load if self.closed else 0.0
                refusal = self.lift.go_to(move.a, load)
                if refusal:
                    self.failed = refusal
                    return
                self._started = True
            elif not self.lift.busy:
                self._next()
        elif move.kind == "pan":
            step = max(-PAN_SPEED * dt, min(PAN_SPEED * dt, move.a - self.pan))
            self.pan += step
            if abs(move.a - self.pan) < 1e-9 and abs(servos_at[0] - self.pan) < ARRIVED:
                self._next()
        elif move.kind == "hand":
            self._hand(move, dt, servos_at[1])
        else:
            self.closed = move.a > 0.5
            self._wait += dt
            if self._wait >= 0.6:  # time for the fingers to travel
                self._next()

    def _hand(self, move: Move, dt: float, at: Joints) -> None:
        out, up = self.hand
        left = math.hypot(move.a - out, move.b - up)
        if left > 1e-9:
            part = min(1.0, HAND_SPEED * dt / left)
            self.hand = (out + (move.a - out) * part, up + (move.b - up) * part)
            joints = self.arm.joints_for(*self.hand)
            if joints is None:
                self.failed = f"the path leaves the arm's reach at {self.hand[0]:.2f} m out"
                return
            self.joints = joints
        elif all(
            abs(now - want) < ARRIVED
            for now, want in zip(
                (at.shoulder, at.elbow, at.wrist),
                (self.joints.shoulder, self.joints.elbow, self.joints.wrist),
                strict=True,
            )
        ):
            self._next()

    def _next(self) -> None:
        self.moves.pop(0)
        self._started = False
        self._wait = 0.0
