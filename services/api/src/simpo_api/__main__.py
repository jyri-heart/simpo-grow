"""Run the API and dashboard: `uv run simpo-api`."""

import argparse
import logging
import os
import time

import uvicorn
from simpo_core import config
from simpo_ledger import Ledger
from simpo_ledger.db import connect
from simpo_orders import Shop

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
    parser.add_argument(
        "--admin-token",
        default=os.environ.get("SIMPO_ADMIN_TOKEN"),
        help="enables the admin API; prefer the SIMPO_ADMIN_TOKEN environment variable",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    db = connect(args.db)
    shop = Shop(db, Ledger(db, time.time()))
    app = create_app(
        TelemetryStore(args.db),
        mqtt=(args.mqtt_host, args.mqtt_port),
        shop=shop,
        admin_token=args.admin_token,
    )
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
