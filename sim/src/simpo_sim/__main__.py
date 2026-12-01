"""Simulator command line.

`uv run simpo-sim day` prints one simulated winter day without any network.
`uv run simpo-sim run` connects a simulated unit to an MQTT broker.
"""

from __future__ import annotations

import argparse
import asyncio
import logging
from datetime import UTC, datetime, timedelta

from simpo_controller import GrowRecipe, decide
from simpo_core import Telemetry, config

from simpo_sim.runner import run
from simpo_sim.unit import SimulatedGrowUnit


def run_day(outside_temp_c: float = -10.0, start: datetime | None = None) -> list[Telemetry]:
    """Simulate 24 hours in one-minute steps and return the telemetry of every minute."""
    now = start or datetime(2026, 1, 15, tzinfo=UTC)
    unit = SimulatedGrowUnit()
    recipe = GrowRecipe()
    history = []
    for _ in range(24 * 60):
        telemetry = unit.read(now.timestamp())
        history.append(telemetry)
        unit.apply(decide(telemetry, recipe, now))
        unit.step(1, outside_temp_c)
        now += timedelta(minutes=1)
    return history


def print_day() -> None:
    print("hour  temp_c  water_%  light  heat")
    for telemetry in run_day()[::60]:
        hour = datetime.fromtimestamp(telemetry.timestamp, UTC).hour
        print(
            f"{hour:>4}  {telemetry.air_temp_c:>6.1f}  {telemetry.water_level_pct:>7.1f}"
            f"  {'on' if telemetry.light_on else 'off':>5}"
            f"  {'on' if telemetry.heat_valve_open else 'off':>4}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Simpo Grow simulator")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("day", help="print one simulated winter day, no network needed")
    live = commands.add_parser("run", help="connect a simulated unit to an MQTT broker")
    live.add_argument("--mqtt-host", default=config.mqtt_host())
    live.add_argument("--mqtt-port", type=int, default=config.mqtt_port())
    live.add_argument("--site", default="dev")
    live.add_argument("--unit", default="sim-1")
    live.add_argument("--speed", type=float, default=1.0, help="simulated minutes per second")
    live.add_argument("--outside-temp", type=float, default=-10.0, help="daily mean, in °C")
    args = parser.parse_args()

    if args.command == "day":
        print_day()
        return
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    try:
        asyncio.run(
            run(args.mqtt_host, args.mqtt_port, args.site, args.unit, args.speed, args.outside_temp)
        )
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
