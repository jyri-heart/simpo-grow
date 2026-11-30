from simpo_core import Command, Telemetry, topics


def test_telemetry_json_roundtrip():
    t = Telemetry("unit-1", 1.0, 21.5, 60.0, 80.0, 6.0, 1.8, light_on=True)
    assert Telemetry.from_json(t.to_json()) == t


def test_command_json_roundtrip():
    c = Command("unit-1", pump_on=True, heat_valve_open=True)
    assert Command.from_json(c.to_json()) == c


def test_from_json_ignores_unknown_keys():
    raw = '{"unit_id": "unit-1", "pump_on": true, "added_in_a_newer_version": 1}'
    assert Command.from_json(raw) == Command("unit-1", pump_on=True)


def test_parse_topic():
    assert topics.parse("simpo/oulu-1/unit-1/telemetry") == ("oulu-1", "unit-1", "telemetry")
    assert topics.parse("other/oulu-1/unit-1/telemetry") is None
    assert topics.parse("simpo/oulu-1/telemetry") is None
    assert topics.parse("simpo//unit-1/telemetry") is None


def test_topics():
    assert topics.telemetry("oulu-1", "unit-1") == "simpo/oulu-1/unit-1/telemetry"
    assert topics.command("oulu-1", "unit-1") == "simpo/oulu-1/unit-1/command"
