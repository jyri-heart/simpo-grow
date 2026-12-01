"""Run a simulated grow unit against a real MQTT broker."""

from __future__ import annotations

import asyncio
import logging
import math
from datetime import UTC, datetime, timedelta

import aiomqtt
from simpo_core import Command, topics

from simpo_sim.unit import SimulatedGrowUnit

log = logging.getLogger(__name__)

RECONNECT_DELAY_S = 2.0
DAILY_SWING_C = 5.0
WARMEST_HOUR = 15


def outside_temp_c(now: datetime, mean_c: float) -> float:
    """A plain daily sine wave around the mean, warmest in mid-afternoon."""
    hour = now.hour + now.minute / 60
    return mean_c + DAILY_SWING_C * math.cos(2 * math.pi * (hour - WARMEST_HOUR) / 24)


async def _apply_commands(client: aiomqtt.Client, unit: SimulatedGrowUnit) -> None:
    async for message in client.messages:
        try:
            unit.apply(Command.from_json(message.payload))
        except (ValueError, TypeError) as exc:
            log.warning("Ignoring malformed command: %s", exc)


async def run(
    host: str,
    port: int,
    site: str = "dev",
    unit_id: str = "sim-1",
    speed: float = 1.0,
    outside_mean_c: float = -10.0,
    start: datetime | None = None,
) -> None:
    """Publish one telemetry message per simulated minute and obey incoming commands.

    `speed` is simulated minutes per real second. Runs forever, reconnecting as needed;
    the simulated unit keeps its state across reconnects.
    """
    unit = SimulatedGrowUnit(unit_id=unit_id)
    now = start or datetime.now(UTC)
    while True:
        try:
            async with aiomqtt.Client(host, port, identifier=f"simpo-sim-{unit_id}") as client:
                await client.subscribe(topics.command(site, unit_id), qos=1)
                log.info("Simulated unit %s/%s connected to %s:%s", site, unit_id, host, port)
                listener = asyncio.create_task(_apply_commands(client, unit))
                try:
                    while not listener.done():
                        payload = unit.read(now.timestamp()).to_json()
                        await client.publish(topics.telemetry(site, unit_id), payload)
                        await asyncio.sleep(1 / speed)
                        unit.step(1, outside_temp_c(now, outside_mean_c))
                        now += timedelta(minutes=1)
                    listener.result()
                finally:
                    listener.cancel()
        except aiomqtt.MqttError as exc:
            log.warning("Simulated unit lost the broker (%s), retrying", exc)
            await asyncio.sleep(RECONNECT_DELAY_S)
