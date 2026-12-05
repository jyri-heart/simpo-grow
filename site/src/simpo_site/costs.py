"""First rough costs: what the site costs to build and to run, as low and high figures.

Every unit cost is a range. Where a public figure was found the range is that figure; where
none was found it is our own guess and marked so. docs/costs.md lists each one with its
source. The totals are an order of magnitude, to be replaced line by line with quotes.

Prices are without value-added tax. An operator that gives the food away cannot deduct the
VAT it pays (docs/regulation.md), so `Costs.with_vat()` adds it: the general rate on
everything bought except food, the food rate on food, nothing on wages.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from simpo_site.crops import MUSHROOM
from simpo_site.site import Result, Site

USD = 0.9  # euros per US dollar: our assumption, no rate was sourced
INTEREST = 0.05  # yearly, for spreading the building cost over each part's life
HOURS_PER_PERSON_YEAR = 1700
VAT = 0.255  # Finland's general rate in 2026
VAT_FOOD = 0.135  # food and restaurant services


@dataclass(frozen=True)
class Line:
    name: str
    low: float  # euros
    high: float
    life_years: float = 0.0  # capital lines only
    guess: bool = False  # True when no public figure was found
    vat: float = VAT  # the rate that is paid on top when it cannot be deducted

    def with_vat(self) -> Line:
        return replace(self, low=self.low * (1 + self.vat), high=self.high * (1 + self.vat))

    @property
    def yearly(self) -> tuple[float, float]:
        """A capital line as a yearly payment over its life."""
        n = self.life_years
        rate = INTEREST / (1 - (1 + INTEREST) ** -n)
        return self.low * rate, self.high * rate


@dataclass(frozen=True)
class Prices:
    # ---- building, euros
    rack_hall_per_canopy_m2: tuple[float, float] = (1500 * USD, 3500 * USD)
    glasshouse_per_m2: tuple[float, float] = (300.0, 700.0)  # guess: turnkey, lit, Finland
    mushroom_room_per_shelf_m2: tuple[float, float] = (500.0, 1500.0)  # guess
    heat_link_per_kw: tuple[float, float] = (300.0, 1600.0)  # low end is a guess
    kitchen_per_meal_a_day: tuple[float, float] = (1000.0, 5000.0)  # low end is a guess
    kitchen_robots: tuple[float, float] = (0.5e6, 1.5e6)  # guess
    floor_robots: tuple[float, float] = (0.3e6, 1.0e6)  # guess
    rover_each: tuple[float, float] = (5000.0, 15000.0)  # guess
    design_and_reserve: tuple[float, float] = (0.2, 0.4)  # share of the lines above
    # ---- running
    electricity_per_mwh: tuple[float, float] = (55.0, 92.0)
    heat_per_mwh: tuple[float, float] = (0.0, 20.0)  # raw data-centre heat: no tariff exists
    bought_food_per_meal: tuple[float, float] = (0.6, 1.0)
    packaging_per_meal: tuple[float, float] = (0.10, 0.25)  # guess
    lettuce_plant: float = 0.086  # seedling and growing medium
    plant_g: float = 200.0  # harvest per rack plant: our assumption
    vine_crop_per_m2: float = 8.4  # plants and medium for a year of tomato
    other_inputs: tuple[float, float] = (1.5, 3.0)  # nutrients, CO2, water: times the above
    substrate_per_tonne: tuple[float, float] = (50.0, 120.0)  # guess
    people: tuple[float, float] = (6.0, 12.0)  # full-time: our guess
    hour: tuple[float, float] = (25.0, 46.0)
    upkeep: tuple[float, float] = (0.02, 0.05)  # of the building cost, a year


def peak_heat_kw(site: Site, outside_c: float = -30.0) -> float:
    return site.glasshouse.demand_kw(outside_c, 0.0, 0.0)


def building(site: Site, p: Prices | None = None) -> list[Line]:
    p = p or Prices()
    meals = site.residents * site.meals_per_resident * 1.04

    def line(name, amount, unit, life, guess=False):
        return Line(name, amount * unit[0], amount * unit[1], life, guess)

    lines = [
        line("rack halls with racks, cranes, lamps", site.canopy_m2, p.rack_hall_per_canopy_m2, 15),
        line(
            "glasshouse with lamps and heating",
            site.glasshouse.floor_m2,
            p.glasshouse_per_m2,
            20,
            True,
        ),
        line("mushroom rooms", site.mushroom_shelf_m2, p.mushroom_room_per_shelf_m2, 15, True),
        line("heat link and heat pump", peak_heat_kw(site), p.heat_link_per_kw, 20),
        line("kitchen with its building", meals, p.kitchen_per_meal_a_day, 15),
        line("kitchen robots and cleaning", 1, p.kitchen_robots, 10, True),
        line("robots in the growing halls", 1, p.floor_robots, 7, True),
        line("delivery robots", site.rovers, p.rover_each, 5, True),
    ]
    low, high = sum(x.low for x in lines), sum(x.high for x in lines)
    share = p.design_and_reserve
    lines.append(Line("design, integration, reserve", low * share[0], high * share[1], 15, True))
    return lines


def running(result: Result, p: Prices | None = None) -> list[Line]:
    """A year of running costs, without the building's upkeep and payments."""
    p = p or Prices()
    site, meals = result.site, result.meals
    harvest = result.harvest_kg
    mwh = sum(result.kwh.values()) / 1000
    heat_mwh = result.total(lambda d: d.heat_from_dc_kwh) / 1000
    rack_kg = sum(harvest[c.name] for c, _ in site.rack_areas)
    plants = rack_kg * 1000 / p.plant_g * p.lettuce_plant + site.glass_crop_m2 * p.vine_crop_per_m2
    substrate_t = harvest[MUSHROOM.name] * MUSHROOM.substrate_kg_per_kg / 1000
    hours = HOURS_PER_PERSON_YEAR

    def line(name, amount, unit, guess=False, vat=VAT):
        return Line(name, amount * unit[0], amount * unit[1], guess=guess, vat=vat)

    return [
        line("electricity", mwh, p.electricity_per_mwh),
        line("data-centre heat", heat_mwh, p.heat_per_mwh, True),
        line("bought-in food", meals, p.bought_food_per_meal, vat=VAT_FOOD),
        line("packaging", meals, p.packaging_per_meal, True),
        line("plants, media, nutrients, CO2", plants, p.other_inputs),
        line("mushroom substrate", substrate_t, p.substrate_per_tonne, True),
        Line(
            "people",
            p.people[0] * hours * p.hour[0],
            p.people[1] * hours * p.hour[1],
            guess=True,
            vat=0.0,
        ),
    ]


@dataclass(frozen=True)
class Costs:
    building: list[Line]
    running: list[Line]
    upkeep: Line
    meals: float

    def with_vat(self) -> Costs:
        """The same costs for an operator that cannot deduct the VAT it pays."""
        return Costs(
            [x.with_vat() for x in self.building],
            [x.with_vat() for x in self.running],
            self.upkeep.with_vat(),
            self.meals,
        )

    @property
    def build(self) -> tuple[float, float]:
        return sum(x.low for x in self.building), sum(x.high for x in self.building)

    @property
    def payments(self) -> tuple[float, float]:
        return sum(x.yearly[0] for x in self.building), sum(x.yearly[1] for x in self.building)

    @property
    def run(self) -> tuple[float, float]:
        lines = [*self.running, self.upkeep]
        return sum(x.low for x in lines), sum(x.high for x in lines)

    @property
    def per_meal(self) -> tuple[float, float]:
        return tuple((a + b) / self.meals for a, b in zip(self.payments, self.run, strict=True))

    @property
    def per_meal_running_only(self) -> tuple[float, float]:
        return self.run[0] / self.meals, self.run[1] / self.meals


def costs(result: Result, p: Prices | None = None) -> Costs:
    p = p or Prices()
    lines = building(result.site, p)
    low, high = sum(x.low for x in lines), sum(x.high for x in lines)
    upkeep = Line("upkeep and spare parts", low * p.upkeep[0], high * p.upkeep[1])
    return Costs(lines, running(result, p), upkeep, result.meals)
