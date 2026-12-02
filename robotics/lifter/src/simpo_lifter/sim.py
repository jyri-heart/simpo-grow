"""A simulated Lifter at a tray bay: a lift motor, supports at several heights, and trays."""

from __future__ import annotations

from dataclasses import dataclass, field

from simpo_carrier.sim import World

from simpo_lifter.geometry import LIFTER
from simpo_lifter.handling import REACH, Handler, Move
from simpo_lifter.lift import STEPS_PER_METRE, Lift

DT = 0.02  # control cycle, seconds
TRAY_DEPTH = 0.06  # a tray's body, from its underside up
INSERTED_WITHIN = 0.03  # the forks are under the supports this close to full reach


@dataclass
class SimulatedLiftMotor:
    """A stepper that follows its step rate exactly, unless told to lose steps."""

    true_height: float = 0.40  # where the carriage really is; unknown to the controller
    bottom: float = LIFTER.lift_min  # where the bottom switch closes
    sent: float = 0.0
    slip: float = 0.0  # fraction of steps lost, to test what happens when the count is wrong
    _rate: float = 0.0

    def set_speed(self, steps_per_s: float) -> None:
        self._rate = steps_per_s

    def steps_sent(self) -> float:
        return self.sent

    def bottom_switch(self) -> bool:
        return self.true_height <= self.bottom

    def advance(self, dt: float) -> None:
        self.sent += self._rate * dt
        moved = self._rate * dt * (1 - self.slip) / STEPS_PER_METRE
        self.true_height = max(self.bottom, self.true_height + moved)


@dataclass
class Bay:
    """Tray supports the robot is standing in front of: height -> weight of the tray there."""

    trays: dict[float, float | None] = field(default_factory=dict)


@dataclass
class LifterWorld:
    """A Lifter standing square in front of a bay, with its forks outside."""

    bay: Bay
    floor: World = field(default_factory=World)
    motor: SimulatedLiftMotor = field(default_factory=SimulatedLiftMotor)
    on_forks: float | None = None  # weight of the tray on the forks, if any
    crash: str | None = None

    def __post_init__(self) -> None:
        self.base = self.floor.base()
        self.lift = Lift(self.motor)
        self._start_x = self.floor.true_pose.x

    @property
    def time(self) -> float:
        return self.floor.time

    @property
    def driven_in(self) -> float:
        return self.floor.true_pose.x - self._start_x

    def run(self, moves: list[Move], timeout: float = 300.0, trace=None) -> Handler:
        """Home the lift if needed, then carry out the moves."""
        if not self.lift.homed:
            self.lift.home()
            while self.lift.busy and self.time < timeout:
                self._cycle(None, trace)
        handler = Handler(self.base, self.lift, moves)
        deadline = self.time + timeout
        while not handler.done and not handler.failed and not self.crash and self.time < deadline:
            self._cycle(handler, trace)
        return handler

    def _cycle(self, handler: Handler | None, trace) -> None:
        if handler:
            handler.step(self.time)
        self.lift.step(DT, self.motor.bottom_switch())
        self.base.step(self.time, DT, bumper=self.floor.touching_wall())
        before, was_in = self.motor.true_height, self.driven_in
        self.motor.advance(DT)
        self.floor.advance(DT)
        self._move_trays(before, self.motor.true_height, was_in)
        if trace is not None:
            trace.append((self.time, self.driven_in, self.motor.true_height, self.on_forks))

    def _move_trays(self, before: float, after: float, was_in: float) -> None:
        inserted = self.driven_in >= REACH - INSERTED_WITHIN
        partly_in = self.driven_in > 0.05
        for height, tray in self.bay.trays.items():
            if inserted and before <= height < after and tray is not None:
                if self.on_forks is not None:
                    self.crash = "lifted a tray into the one already on the forks"
                self.bay.trays[height], self.on_forks = None, tray
            elif inserted and after <= height < before and self.on_forks is not None:
                if tray is not None:
                    self.crash = "put a tray down on top of another"
                self.bay.trays[height], self.on_forks = self.on_forks, None
            elif partly_in and not inserted and before <= height < after and tray is not None:
                self.crash = "lifted a tray with the forks only part of the way in"
            elif partly_in and self.driven_in > was_in:
                # Driving in: neither the forks nor a tray on them may meet a tray in the bay.
                low = after - (0.02 if self.on_forks is None else 0.0)
                high = after + (0.0 if self.on_forks is None else TRAY_DEPTH)
                if tray is not None and low < height + TRAY_DEPTH and high > height:
                    self.crash = "drove into a tray"
