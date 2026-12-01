import json
from pathlib import Path

import pytest
from simpo_controller import GrowRecipe
from simpo_controller.service import handle_telemetry
from simpo_core import Command, Telemetry

import logic

CONFIG = json.loads(
    (Path(__file__).parent.parent / "grow_unit" / "config.example.json").read_text()
)
CAL = CONFIG["calibration"]
FAILSAFE = CONFIG["failsafe"]
OFF = {"light_on": False, "pump_on": False, "heat_valve_open": False, "fan_on": False}
READINGS = {
    "air_temp_c": 21.456,
    "humidity_pct": 61.2,
    "water_level_pct": 80.0,
    "ph": 6.04,
    "ec_ms_cm": 1.79,
}


def sht31_frame(raw_temp, raw_humidity):
    temp = bytes([raw_temp >> 8, raw_temp & 0xFF])
    humidity = bytes([raw_humidity >> 8, raw_humidity & 0xFF])
    return temp + bytes([logic.crc8(temp)]) + humidity + bytes([logic.crc8(humidity)])


def test_crc8_matches_the_sensirion_datasheet_example():
    assert logic.crc8(b"\xbe\xef") == 0x92


def test_sht31_conversion():
    temp, humidity = logic.sht31_convert(sht31_frame(0x6666, 0x8000))
    assert temp == pytest.approx(25.0, abs=0.01)
    assert humidity == pytest.approx(50.0, abs=0.01)


def test_sht31_rejects_corrupt_or_short_data():
    frame = bytearray(sht31_frame(0x6666, 0x8000))
    frame[1] ^= 0x01
    assert logic.sht31_convert(bytes(frame)) is None
    assert logic.sht31_convert(b"\x00\x00") is None


def test_distance_uses_the_newest_valid_frame():
    older = bytes([0xFF, 0x00, 0x64, 0x63])  # 100 mm
    newer = bytes([0xFF, 0x01, 0x2C, 0x2C])  # 300 mm
    assert logic.parse_distance_frame(older) == 100
    assert logic.parse_distance_frame(older + newer) == 300
    assert logic.parse_distance_frame(b"\x2c" + older + newer[:3]) == 100  # partial tail


def test_distance_rejects_bad_checksums_and_noise():
    assert logic.parse_distance_frame(bytes([0xFF, 0x00, 0x64, 0x00])) is None
    assert logic.parse_distance_frame(b"") is None
    assert logic.parse_distance_frame(b"\x01\x02") is None


def test_level_is_clamped_between_empty_and_full():
    assert logic.level_pct(300, CAL) == 0
    assert logic.level_pct(175, CAL) == 50
    assert logic.level_pct(50, CAL) == 100
    assert logic.level_pct(400, CAL) == 0
    assert logic.level_pct(10, CAL) == 100


def test_ph_passes_through_both_calibration_points():
    assert logic.ph_from_volts(CAL["ph7_volts"], CAL) == pytest.approx(7.0)
    assert logic.ph_from_volts(CAL["ph4_volts"], CAL) == pytest.approx(4.0)
    assert logic.ph_from_volts(1.677, CAL) == pytest.approx(6.0, abs=0.01)


def test_ec_is_compensated_to_25_degrees():
    volts = 1.413 / CAL["ec_ms_cm_per_volt"]
    assert logic.ec_from_volts(volts, 25.0, CAL) == pytest.approx(1.413)
    assert logic.ec_from_volts(volts, 20.0, CAL) > 1.413  # cold water conducts less
    assert logic.ec_from_volts(volts, 30.0, CAL) < 1.413


def test_fresh_command_is_obeyed():
    command = json.loads(Command("shelf-1", light_on=True, pump_on=True).to_json())
    outputs = logic.resolve_outputs(command, 10, 0, False, OFF, FAILSAFE)
    assert outputs == {**OFF, "light_on": True, "pump_on": True}


def test_pump_never_runs_on_a_low_reservoir():
    command = {"pump_on": True, "light_on": True}
    assert not logic.resolve_outputs(command, 10, 0, True, OFF, FAILSAFE)["pump_on"]
    assert not logic.resolve_outputs(None, 0, 0, True, OFF, FAILSAFE)["pump_on"]


@pytest.mark.parametrize("command", [None, {"pump_on": False, "heat_valve_open": True}])
def test_unit_looks_after_itself_when_the_controller_is_silent(command):
    last = {**OFF, "light_on": True, "heat_valve_open": True, "fan_on": True}
    stale = FAILSAFE["stale_after_s"] + 1
    watering = logic.resolve_outputs(command, stale, 1800 * 7 + 10, False, last, FAILSAFE)
    resting = logic.resolve_outputs(command, stale, 1800 * 7 + 400, False, last, FAILSAFE)
    assert watering == {**OFF, "light_on": True, "pump_on": True}
    assert resting == {**OFF, "light_on": True}


def test_telemetry_is_understood_by_the_rest_of_the_system():
    outputs = {**OFF, "light_on": True}
    message = logic.telemetry("shelf-1", 1768478400, READINGS, outputs)
    parsed = Telemetry.from_json(json.dumps(message))
    assert parsed.unit_id == "shelf-1"
    assert parsed.air_temp_c == 21.46
    assert parsed.light_on and not parsed.pump_on

    # ...and the controller's reply drives the firmware's outputs.
    _, reply = handle_telemetry("simpo/home/shelf-1/telemetry", json.dumps(message), GrowRecipe())
    obeyed = logic.resolve_outputs(json.loads(reply), 0, 0, False, outputs, FAILSAFE)
    assert set(obeyed) == set(OFF)
    assert obeyed["light_on"]  # noon UTC is inside the default light schedule


def test_nothing_is_reported_when_a_sensor_fails():
    assert logic.telemetry("shelf-1", 0, {**READINGS, "ph": None}, OFF) is None
    assert logic.telemetry("shelf-1", 0, {}, OFF) is None
