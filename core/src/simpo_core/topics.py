"""MQTT topic layout: simpo/<site>/<unit>/<kind>."""

ROOT = "simpo"


def telemetry(site: str, unit_id: str) -> str:
    return f"{ROOT}/{site}/{unit_id}/telemetry"


def command(site: str, unit_id: str) -> str:
    return f"{ROOT}/{site}/{unit_id}/command"
