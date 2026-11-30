"""A deliberately simple thermal and water model of one grow unit.

The coefficients are placeholders, not measurements; replace them once a real unit exists.
"""

from __future__ import annotations

from dataclasses import dataclass

from simpo_core import Command, Telemetry

HEAT_LOSS_PER_MIN = 0.01  # fraction of the inside/outside difference lost per minute
HEAT_VALVE_C_PER_MIN = 0.5
LIGHT_C_PER_MIN = 0.05
FAN_C_PER_MIN = 0.3
PUMP_WATER_PCT_PER_MIN = 0.1


@dataclass
class SimulatedGrowUnit:
    unit_id: str = "sim-1"
    air_temp_c: float = 20.0
    humidity_pct: float = 60.0
    water_level_pct: float = 100.0
    ph: float = 6.0
    ec_ms_cm: float = 1.8
    outside_temp_c: float | None = None
    command: Command | None = None

    def apply(self, command: Command) -> None:
        self.command = command

    def step(self, minutes: float, outside_temp_c: float) -> None:
        """Advance the model by the given number of minutes."""
        cmd = self.command or Command(self.unit_id)
        self.outside_temp_c = outside_temp_c
        delta = HEAT_LOSS_PER_MIN * (outside_temp_c - self.air_temp_c)
        if cmd.heat_valve_open:
            delta += HEAT_VALVE_C_PER_MIN
        if cmd.light_on:
            delta += LIGHT_C_PER_MIN
        if cmd.fan_on:
            delta -= FAN_C_PER_MIN
        self.air_temp_c += delta * minutes
        if cmd.pump_on:
            self.water_level_pct = max(0.0, self.water_level_pct - PUMP_WATER_PCT_PER_MIN * minutes)

    def read(self, timestamp: float) -> Telemetry:
        cmd = self.command or Command(self.unit_id)
        return Telemetry(
            unit_id=self.unit_id,
            timestamp=timestamp,
            air_temp_c=round(self.air_temp_c, 2),
            humidity_pct=self.humidity_pct,
            water_level_pct=round(self.water_level_pct, 2),
            ph=self.ph,
            ec_ms_cm=self.ec_ms_cm,
            light_on=cmd.light_on,
            pump_on=cmd.pump_on,
            heat_valve_open=cmd.heat_valve_open,
            fan_on=cmd.fan_on,
            outside_temp_c=(None if self.outside_temp_c is None else round(self.outside_temp_c, 2)),
        )
