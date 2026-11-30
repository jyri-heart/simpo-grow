"""Connection settings shared by all services, read from the environment."""

import os


def mqtt_host() -> str:
    return os.environ.get("SIMPO_MQTT_HOST", "localhost")


def mqtt_port() -> int:
    return int(os.environ.get("SIMPO_MQTT_PORT", "1883"))
