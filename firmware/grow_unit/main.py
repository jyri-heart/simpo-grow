"""Grow unit firmware: report telemetry over MQTT and drive the actuators.

Speaks the same messages as the simulator, so the controller, API and dashboard need no
changes. Settings come from config.json on the device; see config.example.json.
"""

import json
import time

import machine
import network
import ntptime
from umqtt.simple import MQTTClient

import hardware
import logic

LOOP_MS = 500
RECONNECT_S = 10
WATCHDOG_MS = 120000
ALL_OFF = {"light_on": False, "pump_on": False, "heat_valve_open": False, "fan_on": False}


def connect(config, on_message):
    """Join Wi-Fi, set the clock and connect to the broker. Raises OSError on failure."""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        wlan.connect(config["wifi"]["ssid"], config["wifi"]["password"])
        deadline = time.time() + 30
        while not wlan.isconnected():
            if time.time() > deadline:
                raise OSError("Wi-Fi connection timed out")
            time.sleep_ms(250)
    ntptime.settime()  # schedules depend on the timestamp, so no reports without a clock

    mqtt = config["mqtt"]
    base = "simpo/{}/{}".format(config["site"], config["unit_id"])
    client = MQTTClient("simpo-" + config["unit_id"], mqtt["host"], port=mqtt["port"], keepalive=60)
    client.set_callback(on_message)
    client.connect()
    client.subscribe(base + "/command", qos=1)
    return client, base + "/telemetry"


def main():
    with open("config.json") as file:
        config = json.load(file)
    hw = hardware.Hardware(config["pins"])
    hw.set_outputs(ALL_OFF)
    watchdog = machine.WDT(timeout=WATCHDOG_MS)

    state = {"command": None, "command_at": 0}

    def on_message(topic, payload):
        try:
            command = json.loads(payload)
        except ValueError:
            return
        if isinstance(command, dict):
            state["command"] = command
            state["command_at"] = time.time()

    client = None
    telemetry_topic = None
    retry_at = 0
    report_at = 0
    outputs = dict(ALL_OFF)

    while True:
        watchdog.feed()
        now = time.time()

        if client is None and now >= retry_at:
            try:
                client, telemetry_topic = connect(config, on_message)
                print("connected")
            except OSError as error:
                print("connect failed:", error)
                client = None
                retry_at = time.time() + RECONNECT_S
        if client is not None:
            try:
                client.check_msg()
            except OSError as error:
                print("connection lost:", error)
                client = None
                retry_at = time.time() + RECONNECT_S

        now = time.time()
        outputs = logic.resolve_outputs(
            state["command"],
            now - state["command_at"],
            now,
            hw.water_low(),
            outputs,
            config["failsafe"],
        )
        hw.set_outputs(outputs)

        if client is not None and now >= report_at:
            report_at = now + config["report_interval_s"]
            message = logic.telemetry(
                config["unit_id"],
                now + logic.UNIX_EPOCH_OFFSET,
                hw.read(config["calibration"]),
                outputs,
            )
            if message is None:
                print("sensor read failed, nothing reported")
            else:
                try:
                    client.publish(telemetry_topic, json.dumps(message))
                except OSError as error:
                    print("publish failed:", error)
                    client = None
                    retry_at = time.time() + RECONNECT_S

        time.sleep_ms(LOOP_MS)


main()
