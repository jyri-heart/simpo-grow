"""Run the API and dashboard: `uv run simpo-api`."""

import argparse
import logging
import os

import uvicorn
from simpo_core import config

from simpo_api.app import create_app
from simpo_api.store import TelemetryStore

DEFAULT_DB = "data/simpo.sqlite3"


def main() -> None:
    parser = argparse.ArgumentParser(description="Simpo Grow API and operator dashboard")
    parser.add_argument("--mqtt-host", default=config.mqtt_host())
    parser.add_argument("--mqtt-port", type=int, default=config.mqtt_port())
    parser.add_argument("--db", default=os.environ.get("SIMPO_DB", DEFAULT_DB))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    app = create_app(TelemetryStore(args.db), mqtt=(args.mqtt_host, args.mqtt_port))
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
