"""The whole loop over a real MQTT broker: simulator -> controller -> simulator, and the API."""

import asyncio
import socket
from datetime import UTC, datetime

from simpo_api.live import Hub, ingest
from simpo_api.store import TelemetryStore
from simpo_controller import GrowRecipe
from simpo_controller import service as controller
from simpo_dev import broker
from simpo_sim import runner as simulator

SIMULATED_MINUTES = 4 * 60


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


async def run_stack(store: TelemetryStore) -> None:
    port = free_port()
    mqtt_broker = broker(port)
    await mqtt_broker.start()
    mqtt = ("127.0.0.1", port)
    tasks = [
        asyncio.create_task(controller.run(*mqtt)),
        asyncio.create_task(ingest(*mqtt, store, Hub())),
    ]
    await asyncio.sleep(0.5)  # let both subscribe before the unit starts talking
    start = datetime(2026, 1, 15, 3, tzinfo=UTC)
    tasks.append(asyncio.create_task(simulator.run(*mqtt, site="test", speed=100, start=start)))
    try:
        async with asyncio.timeout(20):
            while len(store.history("test", "sim-1", hours=48)) < SIMULATED_MINUTES:
                await asyncio.sleep(0.1)
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await mqtt_broker.shutdown()


def test_simulated_unit_is_controlled_and_recorded_over_mqtt():
    store = TelemetryStore()
    asyncio.run(run_stack(store))
    readings = store.history("test", "sim-1", hours=48)
    recipe = GrowRecipe()

    # Commands only reach the unit over MQTT, so actuator changes prove the round trip.
    assert any(r.heat_valve_open for r in readings)
    assert any(not r.heat_valve_open for r in readings)
    assert any(r.pump_on for r in readings)
    assert not readings[0].light_on and readings[-1].light_on  # 03:00 -> 07:00 UTC

    # Unheated, the unit would be far below freezing by now. The bounds are loose because
    # the simulator runs much faster than real time, so commands lag by several steps.
    temps = [r.air_temp_c for r in readings]
    assert min(temps) > recipe.temp_min_c - 8
    assert max(temps) < recipe.temp_max_c + 2
    assert all(r.outside_temp_c < 0 for r in readings[1:])
