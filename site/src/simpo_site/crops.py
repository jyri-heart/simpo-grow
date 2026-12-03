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
    # name, space, light, lit h, g/mol, cycle, kcal/kg, protein g/kg, keeps, visits
    Crop("lettuce", "rack", 14, 16, 16.0, 35, 150, 13, 7),
    Crop("leafy greens", "rack", 14, 16, 12.0, 30, 250, 28, 6),
    Crop("herbs", "rack", 16, 16, 9.0, 35, 230, 30, 7),
    Crop("dwarf beans", "rack", 20, 16, 3.0, 65, 310, 18, 6, 4.0),
    Crop("potato", "rack", 22, 16, 9.0, 95, 770, 20, 120, 2.0),
    Crop("tomato", "glasshouse", 25, 18, 8.5, 60, 180, 9, 10),
    Crop("cucumber", "glasshouse", 25, 18, 14.0, 30, 120, 7, 10),
    Crop("sweet pepper", "glasshouse", 25, 18, 4.0, 75, 270, 10, 14),
)
CROPS = {c.name: c for c in _LIST}
