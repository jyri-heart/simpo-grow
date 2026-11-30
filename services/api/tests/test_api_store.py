from dataclasses import replace

from simpo_api.store import TelemetryStore
from simpo_core import Telemetry

BASE = Telemetry("unit-1", 1000.0, 21.5, 60.0, 80.0, 6.0, 1.8, light_on=True, outside_temp_c=-9.5)


def test_roundtrip_preserves_every_field():
    store = TelemetryStore()
    store.add("oulu-1", BASE)
    assert store.latest() == [("oulu-1", BASE)]
    assert store.history("oulu-1", "unit-1", hours=1) == [BASE]


def test_latest_returns_newest_reading_per_unit():
    store = TelemetryStore()
    store.add("oulu-1", BASE)
    store.add("oulu-1", replace(BASE, timestamp=2000.0, air_temp_c=22.0))
    store.add("oulu-1", replace(BASE, unit_id="unit-2", timestamp=1500.0))
    store.add("espoo-1", replace(BASE, timestamp=500.0))
    latest = store.latest()
    assert [(site, t.unit_id, t.timestamp) for site, t in latest] == [
        ("espoo-1", "unit-1", 500.0),
        ("oulu-1", "unit-1", 2000.0),
        ("oulu-1", "unit-2", 1500.0),
    ]


def test_history_window_is_relative_to_newest_reading():
    store = TelemetryStore()
    for hour in range(10):
        store.add("oulu-1", replace(BASE, timestamp=hour * 3600.0))
    assert [t.timestamp for t in store.history("oulu-1", "unit-1", hours=2)] == [
        7 * 3600.0,
        8 * 3600.0,
        9 * 3600.0,
    ]
    assert store.history("oulu-1", "missing", hours=2) == []


def test_data_survives_reopening_the_file(tmp_path):
    path = tmp_path / "nested" / "simpo.sqlite3"
    store = TelemetryStore(path)
    store.add("oulu-1", BASE)
    store.close()
    assert TelemetryStore(path).latest() == [("oulu-1", BASE)]
