from dataclasses import replace
from datetime import datetime

from simpo_controller import GrowRecipe, decide
from simpo_core import Telemetry

RECIPE = GrowRecipe()
BASE = Telemetry("unit-1", 0.0, 22.0, 60.0, 80.0, 6.0, 1.8)


def at(hour: int, minute: int = 30) -> datetime:
    return datetime(2026, 1, 15, hour, minute)


def test_light_follows_schedule():
    assert decide(BASE, RECIPE, at(12)).light_on
    assert not decide(BASE, RECIPE, at(23)).light_on
    assert not decide(BASE, RECIPE, at(5)).light_on


def test_pump_runs_at_start_of_each_period():
    assert decide(BASE, RECIPE, at(12, 2)).pump_on
    assert not decide(BASE, RECIPE, at(12, 30)).pump_on


def test_pump_never_runs_dry():
    empty = replace(BASE, water_level_pct=5.0)
    assert not decide(empty, RECIPE, at(12, 2)).pump_on


def test_heat_opens_when_cold_and_holds_until_midpoint():
    assert decide(replace(BASE, air_temp_c=17.0), RECIPE, at(12)).heat_valve_open
    warming = replace(BASE, air_temp_c=20.0, heat_valve_open=True)
    assert decide(warming, RECIPE, at(12)).heat_valve_open
    assert not decide(replace(warming, air_temp_c=22.0), RECIPE, at(12)).heat_valve_open
    assert not decide(replace(BASE, air_temp_c=20.0), RECIPE, at(12)).heat_valve_open


def test_fan_on_when_hot_or_humid():
    assert decide(replace(BASE, air_temp_c=27.0), RECIPE, at(12)).fan_on
    assert decide(replace(BASE, humidity_pct=80.0), RECIPE, at(12)).fan_on
    assert not decide(BASE, RECIPE, at(12)).fan_on
