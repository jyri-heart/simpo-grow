"""Pins, buses and sensor drivers for the prototype shelf. MicroPython on ESP32 only.

Parts and wiring are described in hardware/prototype-shelf/README.md. Every read method
returns None instead of raising when its sensor does not answer, so one broken sensor cannot
stop the pump and lights from being controlled.
"""

import time

import ds18x20
import onewire
from machine import I2C, UART, Pin

import logic

SHT31_ADDRESS = 0x44
ADS1115_ADDRESS = 0x48
ADS1115_VOLTS_PER_BIT = 4.096 / 32768  # gain setting +/-4.096 V
OUTPUTS = ("light_on", "pump_on", "heat_valve_open", "fan_on")


class Hardware:
    def __init__(self, pins):
        self._outputs = {name: Pin(pins[name], Pin.OUT, value=0) for name in OUTPUTS}
        # The float switch closes to ground while there is water. Pulled up, a low reservoir
        # and a broken wire both read high, so either one stops the pump.
        self._float = Pin(pins["float_switch"], Pin.IN, Pin.PULL_UP)
        self._i2c = I2C(0, sda=Pin(pins["i2c_sda"]), scl=Pin(pins["i2c_scl"]), freq=100000)
        self._onewire = ds18x20.DS18X20(onewire.OneWire(Pin(pins["onewire"])))
        self._water_probes = self._onewire.scan()
        self._uart = UART(2, baudrate=9600, rx=pins["level_uart_rx"], timeout=200)

    def set_outputs(self, outputs):
        for name in OUTPUTS:
            self._outputs[name].value(1 if outputs[name] else 0)

    def water_low(self):
        return self._float.value() == 1

    def read(self, calibration):
        """Read every sensor. Missing values are None."""
        air = self._read_air()
        water_temp = self._read_water_temp()
        distance = self._read_distance()
        ph_volts = self._read_volts(0)
        ec_volts = self._read_volts(1)
        return {
            "air_temp_c": air[0] if air else None,
            "humidity_pct": air[1] if air else None,
            "water_level_pct": (
                None if distance is None else logic.level_pct(distance, calibration)
            ),
            "ph": None if ph_volts is None else logic.ph_from_volts(ph_volts, calibration),
            "ec_ms_cm": (
                None
                if ec_volts is None or water_temp is None
                else logic.ec_from_volts(ec_volts, water_temp, calibration)
            ),
        }

    def _read_air(self):
        try:
            self._i2c.writeto(SHT31_ADDRESS, b"\x24\x00")  # single shot, high repeatability
            time.sleep_ms(20)
            return logic.sht31_convert(self._i2c.readfrom(SHT31_ADDRESS, 6))
        except OSError:
            return None

    def _read_water_temp(self):
        try:
            if not self._water_probes:
                self._water_probes = self._onewire.scan()
            self._onewire.convert_temp()
            time.sleep_ms(750)
            return self._onewire.read_temp(self._water_probes[0])
        except (OSError, IndexError, onewire.OneWireError):
            return None

    def _read_distance(self):
        self._uart.read()  # discard frames that queued up since the last report
        time.sleep_ms(400)  # the sensor sends a new frame every 100 to 300 ms
        data = self._uart.read()
        return logic.parse_distance_frame(data) if data else None

    def _read_volts(self, channel):
        """One single-ended ADS1115 conversion, in volts."""
        config = 0x8000 | ((4 + channel) << 12) | (1 << 9) | (1 << 8) | (4 << 5) | 3
        try:
            self._i2c.writeto(ADS1115_ADDRESS, bytes([0x01, config >> 8, config & 0xFF]))
            time.sleep_ms(10)
            self._i2c.writeto(ADS1115_ADDRESS, b"\x00")
            high, low = self._i2c.readfrom(ADS1115_ADDRESS, 2)
        except OSError:
            return None
        raw = (high << 8) | low
        if raw >= 0x8000:
            raw -= 0x10000
        return raw * ADS1115_VOLTS_PER_BIT
