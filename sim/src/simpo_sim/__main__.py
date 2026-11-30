"""Run one simulated winter day: `uv run simpo-sim`."""

from __future__ import annotations

from datetime import datetime, timedelta

from simpo_controller import GrowRecipe, decide

from simpo_sim.unit import SimulatedGrowUnit


def run_day(outside_temp_c: float = -10.0, start: datetime | None = None) -> list:
    """Simulate 24 hours in one-minute steps and return the telemetry of every minute."""
    now = start or datetime(2026, 1, 15)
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


def main() -> None:
    print("hour  temp_c  water_%  light  heat")
    for telemetry in run_day()[::60]:
        hour = datetime.fromtimestamp(telemetry.timestamp).hour
        print(
            f"{hour:>4}  {telemetry.air_temp_c:>6.1f}  {telemetry.water_level_pct:>7.1f}"
            f"  {'on' if telemetry.light_on else 'off':>5}"
            f"  {'on' if telemetry.heat_valve_open else 'off':>4}"
        )


if __name__ == "__main__":
    main()
