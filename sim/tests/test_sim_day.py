from simpo_controller import GrowRecipe
from simpo_sim.__main__ import run_day


def test_controller_keeps_unit_in_range_through_a_winter_day():
    recipe = GrowRecipe()
    history = run_day(outside_temp_c=-10.0)
    assert len(history) == 24 * 60
    temps = [t.air_temp_c for t in history]
    assert min(temps) >= recipe.temp_min_c - 1
    assert max(temps) <= recipe.temp_max_c + 1


def test_irrigation_uses_water():
    assert run_day()[-1].water_level_pct < 100.0
