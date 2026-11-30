"""Messages exchanged between grow units and the controller.

Kept dependency-free so the same field names can be mirrored in MicroPython firmware.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, fields
from typing import Self


class _Message:
    """JSON (de)serialisation shared by all messages."""

    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, raw: str | bytes) -> Self:
        """Parse a message, ignoring unknown keys so newer senders stay compatible."""
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("message must be a JSON object")
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in known})


@dataclass(frozen=True)
class Command(_Message):
    """Desired actuator states for one grow unit."""

    unit_id: str
    light_on: bool = False
    pump_on: bool = False
    heat_valve_open: bool = False  # data-centre waste heat loop
    fan_on: bool = False


@dataclass(frozen=True)
class Telemetry(_Message):
    """One sensor snapshot from a grow unit, including current actuator states."""

    unit_id: str
    timestamp: float  # Unix seconds
    air_temp_c: float
    humidity_pct: float
    water_level_pct: float
    ph: float
    ec_ms_cm: float
    light_on: bool = False
    pump_on: bool = False
    heat_valve_open: bool = False
    fan_on: bool = False
    outside_temp_c: float | None = None
