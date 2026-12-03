"""A simulated delivery trip: a path with slopes, a door, and food that cools on the way."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from simpo_rover.geometry import ROVER, Rover
from simpo_rover.handover import Lid
from simpo_rover.supervisor import Supervisor
from simpo_rover.thermal import FOOD_HEAT, HOT_LIMIT, THERMOBOX, Box

DT = 0.1
ACCEL = 0.5  # m/s²


@dataclass(frozen=True)
class Leg:
    """A stretch of the path: its length and how steeply it falls (negative: it climbs)."""

    length: float
    downhill_deg: float = 0.0


@dataclass
class Recipient:
    """What the person at the door does, in seconds after the rover arrives."""

    comes_after: float | None = 40.0  # None: nobody comes
    wrong_tries: int = 0
    takes_s: float = 20.0  # lid open


@dataclass
class Trip:
    """One order taken to one door and the rover brought home."""

    path: list[Leg]
    recipient: Recipient = field(default_factory=Recipient)
    food_kg: float = 2.0
    food_temp: float = 75.0
    ambient: float = -10.0
    rover: Rover = ROVER
    box: Box = THERMOBOX
    link_lost: tuple[float, float] | None = None  # (from, to) in seconds
    time: float = 0.0
    position: float = 0.0
    speed: float = 0.0
    log: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.supervisor = Supervisor(self.rover)
        self.lid = Lid()
        self.length = sum(leg.length for leg in self.path)
        self.temp_at_door: float | None = None
        self.paused = 0.0

    def _slope(self, position: float, outward: bool) -> float:
        for leg in self.path:
            if position < leg.length:
                return leg.downhill_deg if outward else -leg.downhill_deg
            position -= leg.length
        return 0.0

    def _cool(self, dt: float, lid_open: bool) -> None:
        capacity = self.food_kg * FOOD_HEAT * 1000
        loss = self.box.loss * (4.0 if lid_open else 1.0)  # an open lid, as a rough guess
        self.food_temp += (self.ambient - self.food_temp) * (1 - math.exp(-loss * dt / capacity))

    def _drive(self, target: float, outward: bool) -> None:
        direction = 1 if target > self.position else -1
        while (target - self.position) * direction > 0.005:
            if not (self.link_lost and self.link_lost[0] <= self.time < self.link_lost[1]):
                self.supervisor.link_heard(self.time)
            self.supervisor.update(lid_alarm=self.lid.alarm)
            if self.supervisor.latched:
                raise RuntimeError(self.supervisor.latched)
            slope = self._slope(min(self.position, self.length - 1e-6), outward)
            limit = self.supervisor.speed_limit(self.time, self.food_kg, slope)
            if limit == 0.0:
                self.paused += DT
            remaining = abs(target - self.position)
            wanted = min(limit, math.sqrt(2 * ACCEL * remaining))
            self.speed = max(min(wanted, self.speed + ACCEL * DT), self.speed - 2 * ACCEL * DT, 0)
            self.position += direction * self.speed * DT
            self.lid.step(DT, lid_open=False, moving=self.speed > 0)
            self._cool(DT, False)
            self.time += DT
        self.speed = 0.0

    def run(self) -> str:
        """Drive out, hand over, drive home. Returns the outcome at the door."""
        self.lid.step(DT, lid_open=False, moving=False)
        self._drive(self.length, outward=True)
        self.temp_at_door = self.food_temp
        self.log.append(f"{self.time / 60:5.1f} min  at the door, food at {self.food_temp:.0f} °C")
        self.lid.arrive("4271")
        arrived, who, opened_at = self.time, self.recipient, None
        tries_left = who.wrong_tries
        while self.lid.may_depart():
            since = self.time - arrived
            lid_open = opened_at is not None and self.time - opened_at < who.takes_s
            if who.comes_after is not None and since >= who.comes_after and opened_at is None:
                if tries_left:
                    self.lid.key("0000")
                    tries_left -= 1
                elif self.lid.key("4271"):
                    opened_at, lid_open = self.time, True
            self.lid.step(DT, lid_open=lid_open, moving=False)
            self._cool(DT, lid_open)
            self.time += DT
        outcome = self.lid.outcome
        self.log.append(f"{self.time / 60:5.1f} min  {outcome}")
        self.lid.depart()
        self._drive(0.0, outward=False)
        self.log.append(f"{self.time / 60:5.1f} min  back at the dock")
        return outcome

    @property
    def arrived_hot(self) -> bool:
        return self.temp_at_door is not None and self.temp_at_door >= HOT_LIMIT
