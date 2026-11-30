"""Pure control logic. No I/O here, so it runs identically against the simulator and real units."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from simpo_core import Command, Telemetry

MIN_WATER_LEVEL_PCT = 10.0  # below this the pump stays off to avoid running dry


@dataclass(frozen=True)
class GrowRecipe:
    """Target conditions for a crop."""

    light_start_hour: int = 6
    light_end_hour: int = 22
    temp_min_c: float = 18.0
    temp_max_c: float = 26.0
    humidity_max_pct: float = 75.0
    irrigation_period_min: int = 60
    irrigation_duration_min: int = 5


def decide(telemetry: Telemetry, recipe: GrowRecipe, now: datetime) -> Command:
    """Return the actuator states the unit should have right now."""
    light_on = recipe.light_start_hour <= now.hour < recipe.light_end_hour

    minute_of_day = now.hour * 60 + now.minute
    in_irrigation_window = minute_of_day % recipe.irrigation_period_min < (
        recipe.irrigation_duration_min
    )
    pump_on = in_irrigation_window and telemetry.water_level_pct >= MIN_WATER_LEVEL_PCT

    # Heat with hysteresis: open below the minimum, keep open until the midpoint is reached.
    temp_mid_c = (recipe.temp_min_c + recipe.temp_max_c) / 2
    if telemetry.air_temp_c < recipe.temp_min_c:
        heat_valve_open = True
    elif telemetry.air_temp_c >= temp_mid_c:
        heat_valve_open = False
    else:
        heat_valve_open = telemetry.heat_valve_open

    fan_on = (
        telemetry.air_temp_c > recipe.temp_max_c or telemetry.humidity_pct > recipe.humidity_max_pct
    )

    return Command(
        unit_id=telemetry.unit_id,
        light_on=light_on,
        pump_on=pump_on,
        heat_valve_open=heat_valve_open,
        fan_on=fan_on,
    )
