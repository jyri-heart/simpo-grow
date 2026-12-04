"""One crane for several aisles: a day of work with a transfer car, step by step.

At the back end of the aisles a transfer car runs across them on its own rails. The crane
drives onto the car, the car carries it to another aisle, and the crane drives in there. So
a hall needs fewer cranes than aisles. The price is that an aisle has no crane most of the
time, and the work cell at its front must live off a small buffer of trays meanwhile.

This follows one crane through a day: which aisle it serves, when it changes, and how long
the robots in each work cell stand idle waiting for it. All times are our assumptions, as
in crane.py. See docs/transfer-car.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from simpo_crane.crane import Crane, times, travel_time
from simpo_crane.layout import BASE, CYCLE_DAYS, Module


@dataclass(frozen=True)
class TransferCar:
    speed: float = 0.5  # m/s across the aisles, with a seven-metre crane standing on it
    accel: float = 0.15
    lane_w: float = 4.4  # the lane across the back of the hall, as wide as the crane is long
    drive_on_s: float = 12.0  # the crane creeps from the aisle rail onto the car, or off it
    lock_s: float = 10.0  # lock the crane on the car, or line up and unlock at the new aisle

    def change_s(self, aisles_apart: int, module: Module, crane: Crane) -> float:
        """From standing at one aisle's station to standing at another's."""
        if aisles_apart == 0:
            return 0.0
        rack = module.positions * (module.tray_l + module.position_gap)
        along = travel_time(rack + module.work_cell_l / 2, crane.travel_speed, crane.travel_accel)
        across = travel_time(aisles_apart * module.width, self.speed, self.accel)
        return 2 * along + 2 * self.drive_on_s + 2 * self.lock_s + across


@dataclass
class Aisle:
    todo: int  # visits still to start today
    delivered: int = 0
    removed: int = 0
    finishes: list[float] = field(default_factory=list)  # when each delivered tray is done
    free_at: list[float] = field(default_factory=list)  # when each station is next free
    busy_s: float = 0.0  # robot work done
    last_finish: float = 0.0

    def done_waiting(self, t: float) -> int:
        return sum(1 for f in self.finishes if f <= t) - self.removed

    def next_done(self) -> float | None:
        """When the next tray not yet taken away is, or was, finished."""
        ordered = sorted(self.finishes)
        return ordered[self.removed] if self.removed < len(ordered) else None

    def deliver(self, t: float, work_s: float) -> None:
        station = min(range(len(self.free_at)), key=self.free_at.__getitem__)
        start = max(t, self.free_at[station])
        self.free_at[station] = start + work_s
        self.finishes.append(start + work_s)
        self.delivered += 1
        self.todo -= 1
        self.busy_s += work_s
        self.last_finish = max(self.last_finish, start + work_s)


@dataclass(frozen=True)
class Shift:
    aisles: int
    visits: int  # tray visits done, all aisles
    hours: float  # until the last tray is back in its rack
    crane_moving_h: float  # fetching and returning trays
    changing_h: float  # on the way between aisles
    changes: int
    cell_hours: float  # until the robots in the last work cell have finished
    cell_idle_share: float  # of that time, the part the stations stood without a tray

    @property
    def crane_busy_share(self) -> float:
        return (self.crane_moving_h + self.changing_h) / self.hours

    def fits(self, work_hours: float = 20.0) -> bool:
        return self.hours <= work_hours


def shift(
    aisles: int,
    module: Module = BASE,
    crane: Crane | None = None,
    car: TransferCar | None = None,
    visits_per_cycle: float = 6.0,
    work_minutes: float = 10.0,
    stations: int = 2,
    buffer: int = 4,
) -> Shift:
    """One crane works through a day's visits in `aisles` aisles.

    Each work cell has `stations` places where robots work and room for `buffer` trays in
    all, working or waiting. The crane stays in an aisle while it can swap a finished tray
    for a fresh one or fill a free place, then goes where it is needed soonest.
    """
    crane, car = crane or Crane(), car or TransferCar()
    t_swap, t_one = times(module, crane).swap_s, times(module, crane).fetch_s
    work_s = work_minutes * 60
    per_aisle = round(module.trays * visits_per_cycle / CYCLE_DAYS)
    cells = [Aisle(todo=per_aisle, free_at=[0.0] * stations) for _ in range(aisles)]
    t, here, moving, changing, changes = 0.0, 0, 0.0, 0.0, 0

    def need(i: int, now: float) -> float | None:
        """The earliest moment the crane has something to do in aisle i."""
        c = cells[i]
        if c.todo and c.delivered - c.removed < buffer:
            return now
        return c.next_done()

    while any(c.todo or c.removed < c.delivered for c in cells):
        c = cells[here]
        waiting = c.done_waiting(t)
        room = c.delivered - c.removed < buffer
        if waiting and c.todo:
            t += t_swap
            moving += t_swap
            c.removed += 1
            c.deliver(t, work_s)
        elif waiting:
            t += t_one
            moving += t_one
            c.removed += 1
        elif room and c.todo:
            t += t_one
            moving += t_one
            c.deliver(t, work_s)
        else:
            # nothing to do here now: go where work appears first, counting the way there
            options = []
            for i in range(aisles):
                when = need(i, t)
                if when is not None:
                    way = car.change_s(abs(i - here), module, crane)
                    options.append((max(when, t + way), way, i))
            ready, way, target = min(options)
            if target != here:
                changes += 1
                changing += way
                here = target
            t = ready
    cell_end = max(c.last_finish for c in cells)
    worked = sum(c.busy_s for c in cells)
    return Shift(
        aisles=aisles,
        visits=per_aisle * aisles,
        hours=t / 3600,
        crane_moving_h=moving / 3600,
        changing_h=changing / 3600,
        changes=changes,
        cell_hours=cell_end / 3600,
        cell_idle_share=1 - worked / (cell_end * stations * aisles),
    )


def most_aisles(work_hours: float = 20.0, limit: int = 16, **options) -> int:
    """The most aisles one crane finishes within the working day."""
    best = 0
    for n in range(1, limit + 1):
        if not shift(n, **options).fits(work_hours):
            break
        best = n
    return best
