"""Run with the MicroPython Unix port: `micropython firmware/tests/smoke_micropython.py`.

Checks that the firmware parses under real MicroPython and that the hardware-independent
logic gives the same answers there as under desktop Python.
"""

import sys

sys.path.insert(0, "firmware/grow_unit")

for name in ("logic", "hardware", "main"):
    path = "firmware/grow_unit/" + name + ".py"
    with open(path) as file:
        compile(file.read(), path, "exec")

import logic  # noqa: E402

CAL = {
    "level_empty_mm": 300,
    "level_full_mm": 50,
    "ph7_volts": 1.5,
    "ph4_volts": 2.032,
    "ec_ms_cm_per_volt": 6.098,
}
FAILSAFE = {"stale_after_s": 300, "pump_period_s": 1800, "pump_on_s": 300}
OFF = {"light_on": False, "pump_on": False, "heat_valve_open": False, "fan_on": False}

assert logic.crc8(b"\xbe\xef") == 0x92
assert logic.parse_distance_frame(bytes([0xFF, 0x01, 0x2C, 0x2C])) == 300
assert logic.parse_distance_frame(b"\x01\x02") is None
assert logic.level_pct(175, CAL) == 50
assert abs(logic.ph_from_volts(2.032, CAL) - 4.0) < 1e-6
assert abs(logic.ec_from_volts(1.413 / 6.098, 25.0, CAL) - 1.413) < 1e-6
assert logic.resolve_outputs({"pump_on": True}, 10, 0, True, OFF, FAILSAFE)["pump_on"] is False
assert logic.resolve_outputs(None, 0, 10, False, OFF, FAILSAFE)["pump_on"] is True
readings = {
    "air_temp_c": 21.0,
    "humidity_pct": 60.0,
    "water_level_pct": 80.0,
    "ph": 6.0,
    "ec_ms_cm": 1.8,
}
assert logic.telemetry("shelf-1", 0, readings, OFF)["air_temp_c"] == 21.0
assert logic.telemetry("shelf-1", 0, {}, OFF) is None
print("firmware smoke test passed")
