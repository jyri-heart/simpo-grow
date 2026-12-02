"""A simulated Tender beside a shelf: servos that take time to move, and pots with holes.

The simulator knows where every pot really is and checks the two things that go wrong with a
gripper and a pot in a hole: letting go of it anywhere but over an empty seat, and moving it
sideways before it is clear of the hole.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from simpo_lifter.lift import Lift
from simpo_lifter.sim import DT, SimulatedLiftMotor

from simpo_tender.arm import ARM, Joints
from simpo_tender.geometry import TENDER, Seat
from simpo_tender.tending import ArmController, Move

SERVO_SPEED = 2.0  # rad/s
GRIP_WITHIN = 0.008  # the fingers catch a tab this close to the point between them
HOLE_DEPTH = 0.05  # a pot must rise this far before it is free of its hole
HOLE_SLACK = 0.006  # and may be this far off-centre while it is still in it
POT_RADIUS = 0.03


def _towards(now: float, want: float, most: float) -> float:
    return now + max(-most, min(most, want - now))


@dataclass
class TenderWorld:
    """A Tender stopped beside the shelf. `pots` maps a seat to whether a pot sits in it."""

    pots: dict[Seat, bool]
    motor: SimulatedLiftMotor = field(
        default_factory=lambda: SimulatedLiftMotor(true_height=0.6, bottom=TENDER.lift_min)
    )
    time: float = 0.0
    held: bool = False
    crash: str | None = None

    def __post_init__(self) -> None:
        self.lift = Lift(self.motor, TENDER)
        self.controller = ArmController(self.lift)
        self.pan = self.controller.pan
        self.joints = self.controller.joints
        self.closed = False

    def tab_of(self, seat: Seat) -> tuple[float, float, float]:
        """Where a seated pot's tab is: across, along and up, from the arm's axis on the floor."""
        up = seat.height + (self.motor.true_height if seat.on_robot else 0.0)
        return seat.out * math.cos(seat.pan), seat.out * math.sin(seat.pan), up

    def fingertips(self) -> tuple[float, float, float]:
        out, up = ARM.position(self.joints)
        return out * math.cos(self.pan), out * math.sin(self.pan), up + self.motor.true_height

    def run(self, moves: list[Move], timeout: float = 300.0, trace=None) -> ArmController:
        if not self.lift.homed:
            self.lift.home()
            while self.lift.busy and self.time < timeout:
                self._cycle(trace)
        self.controller.start(moves)
        deadline = self.time + timeout
        c = self.controller
        while not c.done and not c.failed and not self.crash and self.time < deadline:
            self._cycle(trace)
        return c

    def _cycle(self, trace) -> None:
        c = self.controller
        c.step(DT, (self.pan, self.joints))
        self.lift.step(DT, self.motor.bottom_switch())
        self.motor.advance(DT)
        most = SERVO_SPEED * DT
        self.pan = _towards(self.pan, c.pan, most)
        self.joints = Joints(
            _towards(self.joints.shoulder, c.joints.shoulder, most),
            _towards(self.joints.elbow, c.joints.elbow, most),
            _towards(self.joints.wrist, c.joints.wrist, most),
        )
        self._grip(c.closed)
        self._check_holes()
        self.time += DT
        if trace is not None:
            trace.append((self.time, self.motor.true_height, *self.fingertips(), self.held))

    def _grip(self, closed: bool) -> None:
        if closed == self.closed:
            return
        self.closed = closed
        tips = self.fingertips()
        if closed:
            for seat, full in self.pots.items():
                if full and math.dist(tips, self.tab_of(seat)) <= GRIP_WITHIN:
                    self.pots[seat], self.held = False, True
                    return
        elif self.held:
            self.held = False
            for seat, full in self.pots.items():
                tab = self.tab_of(seat)
                over = math.dist(tips[:2], tab[:2]) <= HOLE_SLACK and abs(tips[2] - tab[2]) <= 0.005
                if over and not full:
                    self.pots[seat] = True
                    return
            self.crash = "let go of a pot that was not seated"

    def _check_holes(self) -> None:
        if not self.held:
            return
        tips = self.fingertips()
        for seat in self.pots:
            tab = self.tab_of(seat)
            off_centre = math.dist(tips[:2], tab[:2])
            in_hole = tab[2] - 0.005 <= tips[2] < tab[2] + HOLE_DEPTH
            if in_hole and HOLE_SLACK < off_centre < 2 * POT_RADIUS:
                self.crash = f"moved a pot sideways while it was in a hole ({seat.name})"
