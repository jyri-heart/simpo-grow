# Firmware

MicroPython firmware for the ESP32 that runs a grow unit. It reads the sensors, switches the
actuators and speaks the same MQTT messages as the simulator, so the controller, API and
dashboard work with it unchanged. Parts and wiring are in
[`hardware/prototype-shelf/`](../hardware/prototype-shelf/README.md).

> **Status: untested on hardware.** The logic in `logic.py` is covered by tests and also runs
> under the MicroPython Unix port in CI. The drivers in `hardware.py` and the loop in `main.py`
> have only been checked to parse under MicroPython; they have never run on an ESP32.

## Layout

| File | Contents |
|---|---|
| `grow_unit/logic.py` | Sensor conversions, failsafe and message building. No hardware access |
| `grow_unit/hardware.py` | Pins, buses and sensor drivers |
| `grow_unit/main.py` | Wi-Fi, clock, MQTT and the main loop |
| `grow_unit/config.example.json` | Settings template: network, pins, failsafe, calibration |

## Behaviour

- **Reports** one telemetry message per `report_interval_s` and **obeys** the controller's
  commands as they arrive.
- **Never runs the pump on a low reservoir.** The float switch overrides every command. A
  broken float switch wire reads as "low", so the fault stops the pump rather than hiding.
- **Looks after itself when the controller is silent.** After `stale_after_s` without a
  command the pump follows a fixed cycle (`pump_on_s` out of every `pump_period_s`), heating
  and fans switch off, and the lights stay as they were.
- **Stays silent rather than guess.** If a required sensor cannot be read, nothing is reported
  for that interval, and the failsafe takes over once commands go stale.
- **Restarts if it hangs.** A hardware watchdog resets the board after two minutes without a
  loop iteration.

The default controller recipe waters for 5 minutes each hour, which suits a flood-style system.
NFT channels need flow most of the time; grow recipes will need a per-unit setting for this.

## Installing

1. Flash MicroPython for ESP32 from <https://micropython.org/download/ESP32_GENERIC/>.
2. Copy `config.example.json` to `config.json`, fill in the Wi-Fi and broker details, and
   check the pins. `config.json` is ignored by git because it holds the Wi-Fi password.
3. Copy the files to the board with [mpremote](https://docs.micropython.org/en/latest/reference/mpremote.html):

   ```sh
   cd firmware/grow_unit
   mpremote cp logic.py hardware.py main.py config.json :
   mpremote reset
   ```

4. Watch the log with `mpremote repl`. Once it prints `connected`, the unit appears on the
   operator dashboard.

`umqtt.simple` is included in the standard ESP32 build. If your build lacks it, run
`mpremote mip install umqtt.simple`.

## Calibration

The values in `config.json` under `calibration` are defaults from the sensor makers'
documentation and must be replaced with measurements from your own probes:

- `ph7_volts`, `ph4_volts`: the voltage read in pH 7.0 and pH 4.0 buffer solutions.
- `ec_ms_cm_per_volt`: 1.413 divided by the voltage read in 1.413 mS/cm solution at 25 °C.
- `level_empty_mm`, `level_full_mm`: the distance from the level sensor to the water surface
  when the reservoir is empty and full.

## Testing

```sh
uv run pytest firmware                              # logic, under desktop Python
micropython firmware/tests/smoke_micropython.py     # the same logic under MicroPython
```
