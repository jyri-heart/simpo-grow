"""Moving things between the buildings: harvest to the kitchen, seedlings to the halls.

Carriers drive crates along a warm service corridor that joins the rack halls' work cells,
the nursery, the kitchen, nutrient recovery and the glasshouse. This counts the trips in a
day and the carriers they take. Route lengths are read off the example site plan
(hardware/site-concept/dimensions.py); loads, speeds and times are our assumptions. The
Carrier's payload has not been estimated yet, so loads here are set by what fits on its
deck, not by what its motors can pull. See docs/logistics.md.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from simpo_site.crops import MUSHROOM
from simpo_site.site import Result

# One way, in metres, along the corridor on the example site plan.
ROUTES = {
    ("rack halls", "kitchen"): 45.0,  # work cells at the halls' north ends, along the spine
    ("glasshouse", "kitchen"): 110.0,  # out at a gable end, up a side corridor, along the spine
    ("mushroom rooms", "kitchen"): 20.0,  # in the service building
    ("nursery", "rack halls"): 45.0,  # 10 m to the west hall, 80 m to the east one
    ("rack halls", "recovery"): 45.0,
    ("glasshouse", "recovery"): 110.0,
    ("kitchen", "recovery"): 35.0,
}


@dataclass(frozen=True)
class Carrier:
    speed: float = 0.8  # m/s, the limit set in the Carrier's software
    crates: int = 2  # 600 x 400 mm crates stacked on the deck
    load_s: float = 40.0  # dock and take crates on at a work cell, or put them off
    available: float = 0.7  # the rest is charging, waiting and getting out of the way


@dataclass(frozen=True)
class Loads:
    """What one crate holds, in kilograms. Leaves are bulky, fruit is heavy."""

    leaves: float = 5.0
    fruit: float = 14.0
    mushrooms: float = 4.0
    waste: float = 12.0
    plants_per_sheet: int = 150  # seedlings in one plug sheet; a sheet takes a crate's place
    plant_g: float = 200.0  # harvest per rack plant, as in costs.py
    trimmings_share: float = 0.25  # of rack and glasshouse harvest: roots, stems, leaves
    kitchen_waste_share: float = 0.10  # of all harvest: peelings and what is not served


@dataclass(frozen=True)
class Flow:
    what: str
    start: str
    end: str
    crates_a_day: float
    window_h: float  # the hours of the day in which it has to be moved

    @property
    def metres(self) -> float:
        return ROUTES[(self.start, self.end)]

    def trips(self, carrier: Carrier) -> int:
        return math.ceil(self.crates_a_day / carrier.crates)

    def trip_s(self, carrier: Carrier) -> float:
        """Out loaded and back with empty crates."""
        return 2 * self.metres / carrier.speed + 2 * carrier.load_s

    def hours(self, carrier: Carrier) -> float:
        return self.trips(carrier) * self.trip_s(carrier) / 3600

    def carriers(self, carrier: Carrier) -> float:
        """Carriers busy on this flow during its window."""
        return self.hours(carrier) / (self.window_h * carrier.available)


def peak_day(result: Result, names: set[str]) -> float:
    """The largest daily harvest of these crops in the year, in kilograms."""
    return max(sum(kg for name, kg in d.harvest_kg.items() if name in names) for d in result.days)


def flows(result: Result, loads: Loads | None = None) -> list[Flow]:
    loads = loads or Loads()
    site = result.site
    rack = {c.name for c, _ in site.rack_areas}
    glass = {name for name, _ in site.glass_plan}
    rack_kg, glass_kg = peak_day(result, rack), peak_day(result, glass)
    mushroom_kg = peak_day(result, {MUSHROOM.name})
    sheets = rack_kg * 1000 / loads.plant_g / loads.plants_per_sheet
    trim, peel = loads.trimmings_share, loads.kitchen_waste_share
    all_kg = rack_kg + glass_kg + mushroom_kg
    return [
        Flow("leaves and herbs", "rack halls", "kitchen", rack_kg / loads.leaves, 8),
        Flow("cucumber, tomato, pepper", "glasshouse", "kitchen", glass_kg / loads.fruit, 8),
        Flow("mushrooms", "mushroom rooms", "kitchen", mushroom_kg / loads.mushrooms, 8),
        Flow("seedlings", "nursery", "rack halls", sheets, 8),
        Flow("roots and trimmings", "rack halls", "recovery", rack_kg * trim / loads.waste, 8),
        Flow("leaves and stems", "glasshouse", "recovery", glass_kg * trim / loads.waste, 8),
        Flow("kitchen waste", "kitchen", "recovery", all_kg * peel / loads.waste, 12),
    ]


@dataclass(frozen=True)
class Fleet:
    flows: list[Flow]
    carrier: Carrier

    @property
    def trips(self) -> int:
        return sum(f.trips(self.carrier) for f in self.flows)

    @property
    def hours(self) -> float:
        return sum(f.hours(self.carrier) for f in self.flows)

    @property
    def km(self) -> float:
        return sum(2 * f.metres * f.trips(self.carrier) for f in self.flows) / 1000

    @property
    def carriers(self) -> int:
        """Enough for all flows at once, and one in reserve."""
        return math.ceil(sum(f.carriers(self.carrier) for f in self.flows)) + 1

    @property
    def busiest_minutes_between_trips(self) -> float:
        """How often a carrier passes on the corridor in the working window, on average."""
        return 8 * 60 / self.trips


def fleet(result: Result, carrier: Carrier | None = None, loads: Loads | None = None) -> Fleet:
    return Fleet(flows(result, loads), carrier or Carrier())
