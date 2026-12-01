from dataclasses import replace

from fastapi.testclient import TestClient
from simpo_api.app import MAX_HISTORY_POINTS, create_app
from simpo_api.live import record
from simpo_api.store import TelemetryStore
from simpo_core import Telemetry

BASE = Telemetry("unit-1", 0.0, 21.5, 60.0, 80.0, 6.0, 1.8, outside_temp_c=-9.5)
TOPIC = "simpo/oulu-1/unit-1/telemetry"


def make():
    store = TelemetryStore()
    app = create_app(store)
    return store, app, TestClient(app)


def test_units_is_empty_before_any_telemetry():
    _, _, client = make()
    assert client.get("/api/units").json() == []


def test_recorded_telemetry_appears_in_units_and_history():
    store, app, client = make()
    for minute in range(3):
        reading = replace(BASE, timestamp=minute * 60.0, air_temp_c=20.0 + minute)
        assert record(TOPIC, reading.to_json(), store, app.state.hub)

    [unit] = client.get("/api/units").json()
    assert unit["site"] == "oulu-1"
    assert unit["telemetry"]["air_temp_c"] == 22.0
    assert unit["received_at"] is not None

    history = client.get("/api/units/oulu-1/unit-1/history").json()
    assert history["timestamp"] == [0.0, 60.0, 120.0]
    assert history["air_temp_c"] == [20.0, 21.0, 22.0]
    assert history["outside_temp_c"] == [-9.5, -9.5, -9.5]


def test_history_is_thinned_but_keeps_newest_reading():
    store, _, client = make()
    count = MAX_HISTORY_POINTS * 2 + 5
    for minute in range(count):
        store.add("oulu-1", replace(BASE, timestamp=minute * 60.0))
    timestamps = client.get("/api/units/oulu-1/unit-1/history?hours=744").json()["timestamp"]
    assert len(timestamps) <= MAX_HISTORY_POINTS
    assert timestamps[-1] == (count - 1) * 60.0
    assert timestamps == sorted(timestamps)


def test_unknown_unit_history_is_404():
    _, _, client = make()
    assert client.get("/api/units/oulu-1/nope/history").status_code == 404


def test_invalid_messages_are_not_recorded():
    store, app, _ = make()
    assert not record(TOPIC, b"not json", store, app.state.hub)
    assert not record("simpo/oulu-1/unit-1/command", BASE.to_json(), store, app.state.hub)
    assert store.latest() == []


def test_subscribers_receive_new_readings():
    store, app, _ = make()
    queue = app.state.hub.subscribe()
    record(TOPIC, BASE.to_json(), store, app.state.hub)
    assert '"air_temp_c": 21.5' in queue.get_nowait()


def test_recipe_and_dashboard_are_served():
    _, _, client = make()
    assert client.get("/api/recipe").json()["temp_min_c"] == 18.0
    page = client.get("/")
    assert page.status_code == 200
    assert "Simpo Grow" in page.text
