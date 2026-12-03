"""How long food in the insulated box stays hot enough, or cold enough.

Food-safety guidance in Finland keeps hot food above 60 °C and chilled food below 6 °C
through transport. The box has no heater or cooler, so the question is how long its
contents take to drift across those lines.

The model treats the contents as one lump at one temperature, losing heat through the walls
as fast as the walls can carry it. It is rough in both directions. A real meal cools fastest
at its edges and every opening of the lid lets heat out, which the model leaves out. A small
load in a large box is also shielded by the air around it, which the model leaves out too, so
it is probably too hard on a single meal. Use it to compare cases, and measure a real box
before trusting any time.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

HOT_LIMIT, COLD_LIMIT = 60.0, 6.0  # °C
FOOD_HEAT = 3.6  # kJ per kg per kelvin, a typical cooked meal
WATER_HEAT = 4.19
ICE_MELT = 334.0  # kJ per kg


@dataclass(frozen=True)
class Box:
    """An insulated box of expanded polypropylene, sizes in metres."""

    outer: tuple[float, float, float] = (0.60, 0.40, 0.32)
    wall: float = 0.04
    conductivity: float = 0.039  # W per metre per kelvin
    leak_factor: float = 1.5  # lid joint and corners, on top of the walls. A guess

    @property
    def loss(self) -> float:
        """Heat flow through the box, in watts per kelvin of difference."""
        a, b, c = (side - self.wall for side in self.outer)  # mid-wall dimensions
        area = 2 * (a * b + a * c + b * c)
        return self.leak_factor * self.conductivity * area / self.wall

    def hold_minutes(
        self,
        food_kg: float,
        start: float,
        ambient: float,
        limit: float,
        ballast_kg: float = 0.0,
        ice_kg: float = 0.0,
    ) -> float:
        """Minutes until the contents drift from `start` to `limit`, in °C.

        `ballast_kg` is water in a closed bottle at the same temperature as the food, which
        adds heat capacity. `ice_kg` is frozen cold packs, which must melt before chilled
        food starts to warm. Infinite if the contents never reach the limit.
        """
        if food_kg <= 0:
            raise ValueError("no food")
        hot = limit > 30  # a limit to stay above; otherwise one to stay below
        if (start < limit) if hot else (start > limit):
            return 0.0  # already on the wrong side
        if (ambient >= limit) if hot else (ambient <= limit):
            return math.inf  # the weather is on the food's side
        capacity = (food_kg * FOOD_HEAT + ballast_kg * WATER_HEAT) * 1000  # J per kelvin
        drift = capacity / self.loss * math.log((start - ambient) / (limit - ambient))
        melting = 0.0
        if ice_kg and ambient > start:
            melting = ice_kg * ICE_MELT * 1000 / (self.loss * (ambient - start))
        return (drift + melting) / 60


THERMOBOX = Box()
