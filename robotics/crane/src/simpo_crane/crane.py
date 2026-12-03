"""How long a stacker crane takes to fetch and return trays, and whether one is enough.

The crane runs along the aisle (x) and its carriage up and down the mast (z), both at once.
Speeds and accelerations are gentle planning guesses for a tray of plants standing in water.
They are not a supplier's figures. The station where the crane hands trays to the work cell
is at the aisle end, at the height of the lowest level.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import product

from simpo_crane.layout import BASE, CYCLE_DAYS, Module


def travel_time(distance: float, speed: float, accel: float) -> float:
    """Seconds to move a distance from rest to rest, speeding up and slowing down evenly."""
    distance = abs(distance)
    if distance == 0:
        return 0.0
    ramp = speed * speed / accel  # distance used to reach full speed and stop again
    if distance < ramp:
        return 2 * math.sqrt(distance / accel)
    return distance / speed + speed / accel


@dataclass(frozen=True)
class Crane:
    travel_speed: float = 2.0  # m/s along the aisle
    travel_accel: float = 0.3  # m/s2; a tray of water must not slosh over
    hoist_speed: float = 0.5
    hoist_accel: float = 0.3
    fork_s: float = 15.0  # reach in, lift or lower, pull back
    deep_fork_s: float = 25.0  # the same for the back tray of a rack two trays deep

    def move(self, a: tuple[float, float], b: tuple[float, float]) -> float:
        along = travel_time(b[0] - a[0], self.travel_speed, self.travel_accel)
        up = travel_time(b[1] - a[1], self.hoist_speed, self.hoist_accel)
        return max(along, up)


@dataclass(frozen=True)
class Times:
    fetch_s: float  # station, slot, station: one tray one way
    swap_s: float  # return one tray and bring another in the same trip
    longest_fetch_s: float

    @property
    def swaps_per_hour(self) -> float:
        return 3600 / self.swap_s


def slots(module: Module) -> list[tuple[float, float]]:
    """Where the carriage stops for each tray position: metres along the aisle and up."""
    pitch = module.tray_l + module.position_gap
    return [
        ((position + 0.5) * pitch, module.first_level + level * module.level_pitch)
        for position, level in product(range(module.positions), range(module.levels))
    ]


def station(module: Module) -> tuple[float, float]:
    return (-module.work_cell_l / 2, module.first_level)


def times(module: Module = BASE, crane: Crane | None = None) -> Times:
    """Average trip times over every slot, each as likely as the next."""
    crane = crane or Crane()
    home, places = station(module), slots(module)
    pitch = module.tray_l + module.position_gap
    # In a rack two trays deep, half the trays stand behind another. Reaching one means
    # setting the front tray down in a free place next door first: two more fork moves and
    # two short trips. It is left there, so the same is not needed again on the way back.
    back_share = (module.depth_trays - 1) / module.depth_trays
    shuffle = 2 * crane.fork_s + 2 * travel_time(pitch, crane.travel_speed, crane.travel_accel)
    fork = (1 - back_share) * crane.fork_s + back_share * crane.deep_fork_s
    extra = back_share * shuffle

    out = [crane.move(home, place) for place in places]
    fetch = [2 * t + fork + crane.fork_s + extra for t in out]
    between = sum(crane.move(a, b) for a, b in product(places, places)) / len(places) ** 2
    mean_out = sum(out) / len(out)
    swap = 2 * mean_out + between + 2 * fork + 2 * crane.fork_s + 2 * extra
    return Times(fetch_s=sum(fetch) / len(fetch), swap_s=swap, longest_fetch_s=max(fetch))


@dataclass(frozen=True)
class Day:
    visits: float  # trays brought to the work cell and taken back, per day
    crane_hours: float  # time the crane spends moving
    cell_hours: float  # time the work cell spends on the trays
    hours: float  # how long the day's work takes, crane and cell together

    @property
    def fits(self) -> bool:
        return self.hours <= 24


def day(
    module: Module = BASE,
    crane: Crane | None = None,
    visits_per_cycle: float = 6.0,
    work_minutes: float = 10.0,
    stations: int = 1,
) -> Day:
    """A day's work for one module.

    Each tray comes to the work cell `visits_per_cycle` times in its crop cycle (planting,
    a look every week, harvest) and the robots there need `work_minutes` for it. With one
    station the crane waits while the robots work; with more, it swaps the next tray
    meanwhile, and the slower of the two sets the pace.
    """
    t = times(module, crane)
    visits = module.trays * visits_per_cycle / CYCLE_DAYS
    crane_hours = visits * t.swap_s / 3600
    cell_hours = visits * work_minutes / 60
    if stations <= 1:
        hours = crane_hours + cell_hours
    else:
        hours = max(crane_hours, cell_hours / stations)
    return Day(visits=visits, crane_hours=crane_hours, cell_hours=cell_hours, hours=hours)
