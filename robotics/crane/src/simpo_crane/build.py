"""How long the crane would take to fit out its own rack module, and what stays hand work.

The idea: everything that repeats in a rack position is one part, a level cassette. It holds
the supports the tray stands on, the lamps for the level below and the water gutter, and it
plugs into water and power as it is set down. The crane carries it on its forks like a tray.
People put up the bare rack frame, the rails and the crane; the crane does the rest.

Every time and every hour of work in here is our own assumption. Nothing has been built,
and no supplier or installer has been asked. See docs/self-assembly.md.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from simpo_crane.crane import Crane, slots, station, times
from simpo_crane.layout import BASE, Module


@dataclass(frozen=True)
class Cassette:
    """One level of one rack position, as a part the crane can carry."""

    frame_kg: float = 14.0  # two folded steel side rails and three cross members
    lamp_kg_per_m2: float = 2.5  # LED bars and their driver, per square metre lit
    gutter_kg: float = 4.0  # drain gutter, feed pipe, valve
    plugs_kg: float = 1.5  # one water coupling pair and one power and data plug

    def mass(self, module: Module = BASE) -> float:
        lamps = self.lamp_kg_per_m2 * module.tray_l * module.tray_d
        return self.frame_kg + lamps + self.gutter_kg + self.plugs_kg


TRAY_FULL_KG = 90.0  # a planted tray with water, our assumption: what the crane must carry


@dataclass(frozen=True)
class Build:
    # ---- the crane
    take_s: float = 20.0  # take a cassette off the stack at the station
    set_s: float = 45.0  # reach in, lower onto the hooks, see that it sits, pull back
    retry_share: float = 0.05  # placements that need a second go
    self_test_s: float = 90.0  # lamp on, valve open, flow seen: the cassette does it alone
    crane_hours_a_day: float = 20.0
    # ---- bringing cassettes to the station
    stack: int = 6  # cassettes in one load on a carrier
    carrier_trip_s: float = 300.0  # from the unloading place to the station and back
    carriers: int = 1
    # ---- hand work, in hours of one person
    frame_h: float = 6.0  # one upright frame: unload, stand, plumb, anchor, brace
    rail_h_per_m: float = 1.5  # floor rail and top guide rail, per metre of aisle
    crane_h: float = 120.0  # put the crane on its rail, wire it, test it
    riser_h: float = 1.0  # join one upright's water and power riser to the mains
    station_h: float = 40.0  # the station and the first test of everything
    fix_h: float = 0.5  # go up and deal with a cassette the crane could not seat
    fail_share: float = 0.01  # cassettes that need that
    # ---- the same fit-out by hand, for comparison
    hand_cassette_h: float = 1.0  # two people and a lift, half an hour: mount, plumb, wire
    hand_tray_h: float = 0.15


@dataclass(frozen=True)
class Plan:
    cassettes: int
    trays: int
    cassette_kg: float
    crane_s_per_cassette: float
    crane_h: float  # crane time for cassettes and trays together
    supply_h: float  # carrier time to bring every cassette
    days: float  # for the fit-out, at the crane's hours a day
    hand_h: float  # person-hours left to people
    all_by_hand_h: float  # person-hours if people did the fit-out as well

    @property
    def saved_h(self) -> float:
        return self.all_by_hand_h - self.hand_h

    @property
    def robot_share(self) -> float:
        """The part of the all-by-hand hours that the crane takes over."""
        return self.saved_h / self.all_by_hand_h


def upright_frames(module: Module) -> int:
    return 2 * (module.positions + 1)


def hand_hours(module: Module, b: Build, cassettes: int) -> float:
    aisle = module.length
    frames = upright_frames(module)
    return (
        frames * (b.frame_h + b.riser_h)
        + aisle * b.rail_h_per_m
        + b.crane_h
        + b.station_h
        + cassettes * b.fail_share * b.fix_h
    )


def plan(
    module: Module = BASE,
    crane: Crane | None = None,
    build: Build | None = None,
    cassette: Cassette | None = None,
) -> Plan:
    crane, b = crane or Crane(), build or Build()
    # Lamps hang under the cassette above, so the top tray needs one more cassette over it.
    with_lid = replace(module, levels=module.levels + 1)
    home, places = station(with_lid), slots(with_lid)
    cassettes = 2 * module.depth_trays * len(places)
    trip = sum(2 * crane.move(home, place) for place in places) / len(places)
    per_cassette = trip + b.take_s + b.set_s * (1 + b.retry_share)
    cassette_h = cassettes * per_cassette / 3600
    tray_h = module.trays * times(module, crane).fetch_s / 3600
    supply_h = cassettes / b.stack * b.carrier_trip_s / b.carriers / 3600
    days = (max(cassette_h, supply_h) + tray_h) / b.crane_hours_a_day
    by_people = hand_hours(module, b, cassettes)
    everything = (
        hand_hours(module, replace(b, fail_share=0.0), cassettes)
        + cassettes * b.hand_cassette_h
        + module.trays * b.hand_tray_h
    )
    return Plan(
        cassettes=cassettes,
        trays=module.trays,
        cassette_kg=(cassette or Cassette()).mass(module),
        crane_s_per_cassette=per_cassette,
        crane_h=cassette_h + tray_h,
        supply_h=supply_h,
        days=days,
        hand_h=by_people,
        all_by_hand_h=everything,
    )
