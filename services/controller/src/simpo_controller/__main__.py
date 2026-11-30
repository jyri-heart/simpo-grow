"""Run the controller service: `uv run simpo-controller`."""

import argparse
import asyncio
import logging

from simpo_core import config

from simpo_controller.service import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Simpo Grow controller service")
    parser.add_argument("--mqtt-host", default=config.mqtt_host())
    parser.add_argument("--mqtt-port", type=int, default=config.mqtt_port())
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    try:
        asyncio.run(run(args.mqtt_host, args.mqtt_port))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
