"""A simulated trolley on a pipe rail: drums that slip, markers along the row, a hard end."""

from __future__ import annotations

from dataclasses import dataclass, field

from simpo_carrier.sim import SimulatedMotors
from simpo_lifter.lift import Lift
from simpo_lifter.sim import DT, SimulatedLiftMotor

from simpo_trolley.geometry import DRUM_R, ON_RAIL
from simpo_trolley.rail import RailDrive
from simpo_trolley.scout import Camera, Scout

HALF_LENGTH = 0.55  # from the middle of the trolley to each end of its chassis
SWITCH_REACH = 0.10  # the end switches are levers that reach this far ahead of the chassis


@dataclass
class RailWorld:
    """A trolley on a rail of the given length. `slip` is the share of drum rotation lost."""

    rail_length: float = 12.0
    slip: float = 0.03
    marker_every: float = 3.0
    true_position: float = 0.75  # of the middle of the trolley, from the start of the rail
    time: float = 0.0
    crash: str | None = None
    motors: SimulatedMotors = field(default_factory=SimulatedMotors)
    lift_motor: SimulatedLiftMotor = field(
        default_factory=lambda: SimulatedLiftMotor(true_height=0.9, bottom=ON_RAIL.lift_min)
    )

    def __post_init__(self) -> None:
        self.rail = RailDrive(self.motors, self.rail_length)
        self.lift = Lift(self.lift_motor, ON_RAIL)
        self._angle = 0.0
        count = int(self.rail_length // self.marker_every)
        self.markers = [0.75] + [i * self.marker_every for i in range(1, count + 1)]
        self.rail.marker_seen(0.75)  # it enters the rail past the first marker

    def end_switch(self) -> bool:
        return (
            self.true_position + HALF_LENGTH >= self.rail_length - SWITCH_REACH
            or self.true_position - HALF_LENGTH <= SWITCH_REACH
        )

    def advance(self) -> None:
        self.motors.advance(DT)
        angle = sum(self.motors.wheel_angles()) / 2
        before = self.true_position
        self.true_position += (angle - self._angle) * DRUM_R * (1 - self.slip)
        self._angle = angle
        self.lift_motor.advance(DT)
        for marker in self.markers:
            if (before - marker) * (self.true_position - marker) < 0:
                self.rail.marker_seen(marker)
        if self.true_position + HALF_LENGTH > self.rail_length:
            self.crash = "ran into the end of the rail"
        self.time += DT

    def cycle(self) -> None:
        self.rail.step(DT, end_switch=self.end_switch())
        self.lift.step(DT, self.lift_motor.bottom_switch())
        self.advance()

    def scan(self, heights: list[float], camera: Camera | None = None, timeout: float = 3600.0):
        """Home the mast, then run the scanning passes. Returns the scout and its pictures."""
        pictures: list = []
        self.lift.home()
        while self.lift.busy and self.time < timeout:
            self.cycle()
        scout = Scout(self.rail, self.lift, heights, camera or Camera(), pictures)
        while not scout.done and not scout.failed and not self.crash and self.time < timeout:
            scout.step()
            self.cycle()
        return scout, pictures
