"""Where heat comes from and goes: the data centre, the glasshouse and the rack halls.

All of it is steady-state bookkeeping, hour by hour: no stored heat, no humidity. Good for
asking "is there enough, and how much is left over", not for designing a heating system.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DataCentre:
    it_kw: float = 5000.0  # electricity the servers use, nearly all of which becomes heat
    capture: float = 0.7  # the part of it that can be collected as warm water
    heat_pump: bool = True  # air-cooled servers give water too cool to heat a glasshouse
    cop: float = 4.5  # heat delivered per unit of electricity the heat pump uses

    @property
    def captured_kw(self) -> float:
        return self.it_kw * self.capture

    @property
    def deliverable_kw(self) -> float:
        """Heat on offer at a useful temperature. A heat pump adds its own electricity."""
        if not self.heat_pump:
            return self.captured_kw
        return self.captured_kw * self.cop / (self.cop - 1)

    def electricity_for(self, heat_kw: float) -> float:
        return heat_kw / self.cop if self.heat_pump else 0.0


@dataclass(frozen=True)
class Glasshouse:
    floor_m2: float = 3000.0
    cover_ratio: float = 1.25  # glass area per floor area, walls and roof slopes included
    u_day: float = 6.0  # W per m2 of glass per degree, single glass
    u_night: float = 3.5  # with the energy screen closed
    transmission: float = 0.7  # the part of outdoor light that reaches the crop
    sun_to_heat: float = 0.6  # the part of that light which ends up warming the air
    day_c: float = 20.0
    night_c: float = 17.0

    def setpoint(self, sun_w: float, lamps_on: bool) -> float:
        return self.day_c if sun_w > 20 or lamps_on else self.night_c

    def demand_kw(self, outside_c: float, sun_w: float, lamp_kw: float) -> float:
        """Heat needed this hour to hold the setpoint. Never negative: extra heat is vented."""
        u = self.u_day if sun_w > 20 else self.u_night
        want = self.setpoint(sun_w, lamp_kw > 0)
        loss = u * self.floor_m2 * self.cover_ratio * (want - outside_c) / 1000
        gain = sun_w * self.transmission * self.sun_to_heat * self.floor_m2 / 1000 + lamp_kw
        return max(0.0, loss - gain)


@dataclass(frozen=True)
class HallCooling:
    """The rack halls make more heat than they need. It has to be taken out."""

    free_below_c: float = 10.0  # outdoor air cools the hall for the cost of the fans
    fan_share: float = 0.03  # fan electricity per unit of heat removed
    chiller_cop: float = 5.0  # heat removed per unit of electricity when it is warm outside

    def electricity_kw(self, heat_kw: float, outside_c: float) -> float:
        if outside_c < self.free_below_c:
            return heat_kw * self.fan_share
        return heat_kw / self.chiller_cop
