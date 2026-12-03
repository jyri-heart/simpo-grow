"""The kitchen as a batch cook-chill line: wash, cook, portion, chill, store.

Each step has a capacity and the slowest one sets the day. The equipment sizes are ones
that are sold today; the hours and batch times are our assumptions. See docs/kitchen.md.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Kitchen:
    lines: int = 1
    # ---- washing and cutting our own produce
    wash_kg_per_h: float = 200.0  # the smallest stage of a modular leaf washing line
    wash_hours: float = 6.0
    # ---- cooking in stirring kettles that also chill
    kettles: int = 2
    kettle_l: float = 300.0
    kettle_fill: float = 0.8
    batch_h: float = 3.0  # fill, cook, pump out and clean in place: an assumption
    cook_hours: float = 12.0
    cooked_g_per_meal: float = 330.0  # stew, soup, porridge, sauce, grains
    cold_g_per_meal: float = 120.0  # washed leaves and cut vegetables, never heated
    # ---- portioning into trays and sealing
    trays_per_min: float = 20.0
    packing_hours: float = 4.0
    # ---- chilling: from 60 C to 6 C within four hours
    chiller_kg: float = 400.0  # one load
    chill_h: float = 2.0
    chill_hours: float = 14.0
    # ---- what a meal takes
    kwh_per_meal: float = 1.5  # whole kitchen, with cooling and ventilation: 1 to 2
    water_l_per_meal: float = 15.0  # with washing of produce, crates and the line: 10 to 20
    floor_m2_per_1000_meals: float = 90.0
    shelf_life_days: int = 2  # chilled meals, until studies allow more

    @property
    def meal_kg(self) -> float:
        return (self.cooked_g_per_meal + self.cold_g_per_meal) / 1000

    def steps(self, produce_g_per_meal: float) -> dict[str, float]:
        """Meals a day each step can carry."""
        cooked_kg = self.kettles * self.kettle_l * self.kettle_fill * self.cook_hours / self.batch_h
        one = {
            "washing": self.wash_kg_per_h * self.wash_hours / (produce_g_per_meal / 1000),
            "cooking": cooked_kg / (self.cooked_g_per_meal / 1000),
            "packing": self.trays_per_min * 60 * self.packing_hours,
            "chilling": self.chiller_kg * self.chill_hours / self.chill_h / self.meal_kg,
        }
        return {step: self.lines * meals for step, meals in one.items()}

    def meals_per_day(self, produce_g_per_meal: float) -> float:
        return min(self.steps(produce_g_per_meal).values())

    def slowest(self, produce_g_per_meal: float) -> str:
        steps = self.steps(produce_g_per_meal)
        return min(steps, key=steps.get)

    def floor_m2(self, meals_per_day: float) -> float:
        return self.floor_m2_per_1000_meals * meals_per_day / 1000
