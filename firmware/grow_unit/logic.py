"""Hardware-independent logic of the grow unit firmware.

Runs unchanged on MicroPython and on desktop Python, where the tests exercise it. Anything
that touches pins or buses lives in hardware.py instead.
"""

UNIX_EPOCH_OFFSET = 946684800  # MicroPython on ESP32 counts seconds from 2000-01-01
EC_TEMP_COEFFICIENT = 0.0185  # conductivity change per degree C, relative to 25 C


def crc8(data):
    """CRC used by Sensirion sensors (polynomial 0x31, initial value 0xFF)."""
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ 0x31) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def sht31_convert(data):
    """Turn a 6-byte SHT31 measurement into (temp_c, humidity_pct), or None if corrupt."""
    if len(data) != 6 or crc8(data[0:2]) != data[2] or crc8(data[3:5]) != data[5]:
        return None
    raw_temp = (data[0] << 8) | data[1]
    raw_humidity = (data[3] << 8) | data[4]
    return -45 + 175 * raw_temp / 65535, 100 * raw_humidity / 65535


def parse_distance_frame(buffer):
    """Distance in mm from the newest valid A02YYUW frame in a UART buffer, or None.

    A frame is 0xFF, high byte, low byte, checksum, where the checksum is the low byte of the
    sum of the first three.
    """
    for start in range(len(buffer) - 4, -1, -1):
        header, high, low, checksum = buffer[start : start + 4]
        if header == 0xFF and (header + high + low) & 0xFF == checksum:
            return (high << 8) | low
    return None


def level_pct(distance_mm, calibration):
    """Reservoir fill level from the distance between the sensor and the water surface."""
    empty = calibration["level_empty_mm"]
    full = calibration["level_full_mm"]
    pct = 100 * (empty - distance_mm) / (empty - full)
    return max(0.0, min(100.0, pct))


def ph_from_volts(volts, calibration):
    """Two-point linear calibration against pH 7 and pH 4 buffer solutions."""
    v7 = calibration["ph7_volts"]
    v4 = calibration["ph4_volts"]
    return 7.0 + (volts - v7) * (4.0 - 7.0) / (v4 - v7)


def ec_from_volts(volts, water_temp_c, calibration):
    """Conductivity in mS/cm, compensated to its 25 C equivalent."""
    raw = volts * calibration["ec_ms_cm_per_volt"]
    return raw / (1 + EC_TEMP_COEFFICIENT * (water_temp_c - 25))


def resolve_outputs(command, command_age_s, uptime_s, water_low, last_outputs, failsafe):
    """Decide what the actuators should do right now.

    Normally the controller's latest command is obeyed. If the controller has been silent for
    too long the unit looks after itself: the pump follows a fixed cycle so roots stay wet,
    heating and fans switch off, and the lights stay as they were. Whatever the source, the
    pump never runs while the reservoir is low.
    """
    if command is not None and command_age_s <= failsafe["stale_after_s"]:
        outputs = {
            "light_on": bool(command.get("light_on")),
            "pump_on": bool(command.get("pump_on")),
            "heat_valve_open": bool(command.get("heat_valve_open")),
            "fan_on": bool(command.get("fan_on")),
        }
    else:
        in_cycle = uptime_s % failsafe["pump_period_s"] < failsafe["pump_on_s"]
        outputs = {
            "light_on": bool(last_outputs.get("light_on")),
            "pump_on": in_cycle,
            "heat_valve_open": False,
            "fan_on": False,
        }
    if water_low:
        outputs["pump_on"] = False
    return outputs


REQUIRED_READINGS = ("air_temp_c", "humidity_pct", "water_level_pct", "ph", "ec_ms_cm")


def telemetry(unit_id, timestamp, readings, outputs):
    """Build the telemetry message, or return None if a required reading is missing.

    Field names match simpo_core.models.Telemetry. A unit that cannot read its sensors stays
    silent rather than report guesses, and falls back to its failsafe once commands go stale.
    """
    message = {"unit_id": unit_id, "timestamp": timestamp}
    for name in REQUIRED_READINGS:
        if readings.get(name) is None:
            return None
        message[name] = round(readings[name], 2)
    message.update(outputs)
    return message
