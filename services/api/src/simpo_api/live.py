"""Live telemetry: MQTT ingestion and fan-out to connected dashboards."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import asdict

import aiomqtt
from simpo_core import Telemetry, topics

from simpo_api.store import TelemetryStore

log = logging.getLogger(__name__)

RECONNECT_DELAY_S = 2.0
SUBSCRIBER_BACKLOG = 200


def event(site: str, telemetry: Telemetry, received_at: float | None) -> dict:
    return {"site": site, "received_at": received_at, "telemetry": asdict(telemetry)}


class Hub:
    """Tracks when each unit was last heard from and pushes new readings to subscribers."""

    def __init__(self) -> None:
        self.received_at: dict[tuple[str, str], float] = {}
        self._subscribers: set[asyncio.Queue[str]] = set()

    def subscribe(self) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue(SUBSCRIBER_BACKLOG)
        self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[str]) -> None:
        self._subscribers.discard(queue)

    def publish(self, site: str, telemetry: Telemetry) -> None:
        now = time.time()
        self.received_at[site, telemetry.unit_id] = now
        message = json.dumps(event(site, telemetry, now))
        for queue in self._subscribers:
            if queue.full():  # a stalled browser tab must not hold up the others
                queue.get_nowait()
            queue.put_nowait(message)


def record(topic: str, payload: bytes | str, store: TelemetryStore, hub: Hub) -> bool:
    """Store and broadcast one telemetry message. Returns False if it was not valid."""
    parsed = topics.parse(topic)
    if parsed is None or parsed[2] != topics.TELEMETRY:
        return False
    try:
        telemetry = Telemetry.from_json(payload)
    except (ValueError, TypeError) as exc:
        log.warning("Ignoring malformed telemetry on %s: %s", topic, exc)
        return False
    store.add(parsed[0], telemetry)
    hub.publish(parsed[0], telemetry)
    return True


async def ingest(host: str, port: int, store: TelemetryStore, hub: Hub) -> None:
    """Record all telemetry forever, reconnecting whenever the broker connection drops."""
    while True:
        try:
            async with aiomqtt.Client(host, port, identifier="simpo-api") as client:
                await client.subscribe(topics.ALL_TELEMETRY)
                log.info("API connected to %s:%s", host, port)
                async for message in client.messages:
                    record(message.topic.value, message.payload, store, hub)
        except aiomqtt.MqttError as exc:
            log.warning("API lost the broker (%s), retrying", exc)
            await asyncio.sleep(RECONNECT_DELAY_S)
