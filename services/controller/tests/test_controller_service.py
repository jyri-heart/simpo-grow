from simpo_controller import GrowRecipe
from simpo_controller.service import handle_telemetry
from simpo_core import Command, Telemetry

RECIPE = GrowRecipe()
NOON_UTC = 1768478400.0  # 2026-01-15 12:00:00 UTC


def test_cold_unit_gets_heat_and_light_at_noon():
    telemetry = Telemetry("unit-1", NOON_UTC + 1800, 16.0, 60.0, 80.0, 6.0, 1.8)
    topic, payload = handle_telemetry("simpo/oulu-1/unit-1/telemetry", telemetry.to_json(), RECIPE)
    assert topic == "simpo/oulu-1/unit-1/command"
    command = Command.from_json(payload)
    assert command.heat_valve_open
    assert command.light_on
    assert not command.pump_on


def test_malformed_payloads_are_ignored():
    assert handle_telemetry("simpo/oulu-1/unit-1/telemetry", b"not json", RECIPE) is None
    assert handle_telemetry("simpo/oulu-1/unit-1/telemetry", b"[1, 2]", RECIPE) is None
    assert handle_telemetry("simpo/oulu-1/unit-1/telemetry", b'{"unit_id": "u"}', RECIPE) is None


def test_wrongly_typed_readings_do_not_crash_the_controller():
    reading = Telemetry("unit-1", NOON_UTC, 20.0, 60.0, 80.0, 6.0, 1.8).to_json()
    for field, bad in (("air_temp_c", "null"), ("timestamp", '"soon"'), ("timestamp", "1e30")):
        broken = reading.replace(f'"{field}": ', f'"{field}": {bad}, "was": ')
        assert handle_telemetry("simpo/oulu-1/unit-1/telemetry", broken, RECIPE) is None


def test_other_topics_are_ignored():
    telemetry = Telemetry("unit-1", NOON_UTC, 20.0, 60.0, 80.0, 6.0, 1.8)
    assert handle_telemetry("simpo/oulu-1/unit-1/command", telemetry.to_json(), RECIPE) is None
    assert handle_telemetry("elsewhere/a/b/telemetry", telemetry.to_json(), RECIPE) is None
