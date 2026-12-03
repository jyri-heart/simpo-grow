"""The crops, as a handful of numbers each.

Growth here is one rule: a crop turns light into harvest at a fixed rate, `g_per_mol` grams
of edible fresh weight for each mole of light on its canopy. The rate is set so that a crop
given its usual light yields what growers report in a year; see docs/crops.md for the
figures and their sources. It is a way to scale known yields with light, not plant science.
"""

from __future__ import annotations

from dataclasses import dataclass

SUN_MOL_PER_KWH = 7.3  # moles of plant-usable light in a kWh of sunshine
LED_MOL_PER_KWH = 10.8  # a lamp of 3.0 micromoles per joule
LAMP_REACHES_CROP = 0.85  # the rest lights aisles, walls and frames


@dataclass(frozen=True)
class Crop:
    name: str
    space: str  # "rack" under lamps only, or "glasshouse"
    light: float  # moles of light per m2 a day the crop is given (rack) or aimed at (glasshouse)
    lit_hours: float  # hours a day the lamps may run for it
    g_per_mol: float  # edible fresh grams harvested per mole of light
    cycle_days: int  # rack: sowing to harvest. Glasshouse: planting to the first harvest
    kcal_per_kg: float
    protein_g_per_kg: float
    keeps_days: int  # how long the harvest keeps in cold storage
    visits: float = 3.0  # rack crops: times a tray comes to the work cell per cycle
    levels: int = 1  # rack levels of height the crop takes: tall crops take two

    @property
    def yearly_kg_per_m2(self) -> float:
        """What a square metre yields in a year at the full light, once it is in production."""
        return 365 * self.light * self.g_per_mol / 1000

    @property
    def lamp_kw_per_m2(self) -> float:
        """Lamp power over a square metre of crop that gives the full light in the lit hours."""
        return self.light / self.lit_hours / LED_MOL_PER_KWH / LAMP_REACHES_CROP

    @property
    def lamp_kwh_per_kg(self) -> float:
        """Lamp electricity per kilogram, if all the light came from lamps."""
        return 1000 / self.g_per_mol / LED_MOL_PER_KWH / LAMP_REACHES_CROP

    @property
    def lamp_kwh_per_1000_kcal(self) -> float:
        return 1000 * self.lamp_kwh_per_kg / self.kcal_per_kg


def crop(name: str) -> Crop:
    return CROPS[name]


_LIST = (
    # name, space, light, lit h, g/mol, cycle, kcal/kg, protein g/kg, keeps, visits, levels
    Crop("lettuce", "rack", 15, 16, 12.0, 30, 150, 14, 7),
    Crop("leafy greens", "rack", 17, 16, 4.5, 30, 230, 29, 6),  # spinach; kale and pak choi
    Crop("herbs", "rack", 16, 16, 6.0, 35, 230, 32, 7),  # basil; the rate is our guess
    Crop("bush beans", "rack", 24, 16, 5.0, 80, 310, 18, 6, 4.0, 2),
    Crop("potato", "rack", 28, 16, 3.7, 120, 770, 20, 120, 2.0, 2),
    Crop("tomato", "glasshouse", 25, 18, 8.5, 60, 180, 9, 10),
    Crop("cucumber", "glasshouse", 25, 18, 14.0, 30, 150, 7, 10),
    Crop("sweet pepper", "glasshouse", 25, 18, 4.0, 85, 280, 10, 14),
)
CROPS = {c.name: c for c in _LIST}


@dataclass(frozen=True)
class Mushroom:
    """Grown in the dark on bought-in compost or straw. No light, so no rate per mole."""

    name: str = "mushrooms"
    kg_per_shelf_m2_year: float = 115.0  # Finnish growers' average
    kcal_per_kg: float = 220.0
    protein_g_per_kg: float = 31.0
    keeps_days: int = 6
    cycle_days: int = 45  # filling a room to the first flush
    kwh_per_kg: float = 2.2  # one grower's figure, not verified
    substrate_kg_per_kg: float = 4.0  # our guess: no figure found


MUSHROOM = Mushroom()
