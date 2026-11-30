"""Run everything in one process: `uv run simpo-dev`, then open http://127.0.0.1:8000."""

import argparse
import asyncio
import logging

import uvicorn
from simpo_api.app import create_app
from simpo_api.store import TelemetryStore
from simpo_controller import service as controller
from simpo_sim import runner as simulator

from simpo_dev import broker


async def serve(args: argparse.Namespace) -> None:
    mqtt = ("127.0.0.1", args.mqtt_port)
    mqtt_broker = broker(args.mqtt_port)
    await mqtt_broker.start()
    app = create_app(TelemetryStore(args.db), mqtt=mqtt)
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=args.port))
    background = [
        asyncio.create_task(controller.run(*mqtt)),
        asyncio.create_task(simulator.run(*mqtt, speed=args.speed)),
    ]
    try:
        await server.serve()
    finally:
        for task in background:
            task.cancel()
        await mqtt_broker.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="Simpo Grow local development stack")
    parser.add_argument("--port", type=int, default=8000, help="dashboard port")
    parser.add_argument("--mqtt-port", type=int, default=1883)
    parser.add_argument("--db", default=":memory:", help="SQLite file; in memory by default")
    parser.add_argument("--speed", type=float, default=5.0, help="simulated minutes per second")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("amqtt").setLevel(logging.WARNING)
    logging.getLogger("transitions").setLevel(logging.WARNING)
    try:
        asyncio.run(serve(args))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
