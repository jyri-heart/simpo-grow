"""Telemetry storage.

SQLite keeps local development free of infrastructure. The planned production store is
PostgreSQL with TimescaleDB behind this same interface.
"""

from __future__ import annotations

import sqlite3
from dataclasses import astuple, fields
from pathlib import Path

from simpo_core import Telemetry

_COLUMNS = [f.name for f in fields(Telemetry)]
_BOOLS = {f.name for f in fields(Telemetry) if f.type == "bool"}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS telemetry (
    site TEXT NOT NULL,
    unit_id TEXT NOT NULL,
    timestamp REAL NOT NULL,
    air_temp_c REAL NOT NULL,
    humidity_pct REAL NOT NULL,
    water_level_pct REAL NOT NULL,
    ph REAL NOT NULL,
    ec_ms_cm REAL NOT NULL,
    light_on INTEGER NOT NULL,
    pump_on INTEGER NOT NULL,
    heat_valve_open INTEGER NOT NULL,
    fan_on INTEGER NOT NULL,
    outside_temp_c REAL,
    PRIMARY KEY (site, unit_id, timestamp)
) WITHOUT ROWID
"""


def _from_row(row: sqlite3.Row) -> Telemetry:
    return Telemetry(**{c: bool(row[c]) if c in _BOOLS else row[c] for c in _COLUMNS})


class TelemetryStore:
    def __init__(self, path: str | Path = ":memory:") -> None:
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        # Used from one thread at a time: the event loop in production, test threads in tests.
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute(_SCHEMA)
        self._db.commit()

    def close(self) -> None:
        self._db.close()

    def add(self, site: str, telemetry: Telemetry) -> None:
        placeholders = ", ".join("?" * (len(_COLUMNS) + 1))
        self._db.execute(
            f"INSERT OR REPLACE INTO telemetry (site, {', '.join(_COLUMNS)})"
            f" VALUES ({placeholders})",
            (site, *astuple(telemetry)),
        )
        self._db.commit()

    def latest(self) -> list[tuple[str, Telemetry]]:
        """The newest reading of every unit, as (site, telemetry), ordered by site and unit."""
        rows = self._db.execute(
            """
            SELECT t.* FROM telemetry t
            JOIN (
                SELECT site, unit_id, MAX(timestamp) AS timestamp
                FROM telemetry GROUP BY site, unit_id
            ) newest USING (site, unit_id, timestamp)
            ORDER BY t.site, t.unit_id
            """
        ).fetchall()
        return [(row["site"], _from_row(row)) for row in rows]

    def history(self, site: str, unit_id: str, hours: float) -> list[Telemetry]:
        """Readings from the last `hours` before the unit's newest reading, oldest first."""
        rows = self._db.execute(
            """
            SELECT * FROM telemetry
            WHERE site = ? AND unit_id = ? AND timestamp >= (
                SELECT MAX(timestamp) FROM telemetry WHERE site = ? AND unit_id = ?
            ) - ?
            ORDER BY timestamp
            """,
            (site, unit_id, site, unit_id, hours * 3600),
        ).fetchall()
        return [_from_row(row) for row in rows]
