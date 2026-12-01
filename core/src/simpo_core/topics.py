"""MQTT topic layout: simpo/<site>/<unit>/<kind>."""

ROOT = "simpo"
TELEMETRY = "telemetry"
COMMAND = "command"

ALL_TELEMETRY = f"{ROOT}/+/+/{TELEMETRY}"


def telemetry(site: str, unit_id: str) -> str:
    return f"{ROOT}/{site}/{unit_id}/{TELEMETRY}"


def command(site: str, unit_id: str) -> str:
    return f"{ROOT}/{site}/{unit_id}/{COMMAND}"


def parse(topic: str) -> tuple[str, str, str] | None:
    """Split a topic into (site, unit_id, kind), or return None if it is not one of ours."""
    parts = topic.split("/")
    if len(parts) != 4 or parts[0] != ROOT or not all(parts):
        return None
    return parts[1], parts[2], parts[3]
