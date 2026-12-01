"""MQTT front end for the control logic: telemetry in, command out."""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime

import aiomqtt
from simpo_core import Telemetry, topics

from simpo_controller.control import GrowRecipe, decide

log = logging.getLogger(__name__)

RECONNECT_DELAY_S = 2.0


def handle_telemetry(
    topic: str, payload: bytes | str, recipe: GrowRecipe
) -> tuple[str, str] | None:
    """Turn one telemetry message into the (topic, payload) of the command to publish.

    Returns None for messages that are not valid telemetry. Schedules follow the unit's own
    timestamp, read as UTC, so accelerated simulators and real units behave the same.
    """
    parsed = topics.parse(topic)
    if parsed is None or parsed[2] != topics.TELEMETRY:
        return None
    site, unit_id, _ = parsed
    try:
        telemetry = Telemetry.from_json(payload)
        now = datetime.fromtimestamp(telemetry.timestamp, UTC)
        command = decide(telemetry, recipe, now)
    except (ValueError, TypeError, OverflowError, OSError) as exc:
        # Wrong types inside otherwise valid JSON surface here, e.g. a null reading.
        log.warning("Ignoring malformed telemetry on %s: %s", topic, exc)
        return None
    return topics.command(site, unit_id), command.to_json()


async def run(host: str, port: int, recipe: GrowRecipe | None = None) -> None:
    """Serve forever, reconnecting whenever the broker connection drops."""
    recipe = recipe or GrowRecipe()
    while True:
        try:
            async with aiomqtt.Client(host, port, identifier="simpo-controller") as client:
                await client.subscribe(topics.ALL_TELEMETRY)
                log.info("Controller connected to %s:%s", host, port)
                async for message in client.messages:
                    reply = handle_telemetry(message.topic.value, message.payload, recipe)
                    if reply is not None:
                        await client.publish(reply[0], reply[1], qos=1)
        except aiomqtt.MqttError as exc:
            log.warning("Controller lost the broker (%s), retrying", exc)
            await asyncio.sleep(RECONNECT_DELAY_S)
