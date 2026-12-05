import math

import pytest
from simpo_carrier.sizing import LOADS, Base, Load, sill_force, size


def test_weight_is_shared_between_wheels_and_casters():
    s = size(LOADS[2])
    assert 2 * (s.on_casters_kg + s.on_wheels_kg) == pytest.approx(s.kg)
    assert s.on_wheels_kg > s.on_casters_kg  # the drive wheels sit under most of the load


def test_two_crates_of_fruit_are_within_every_limit():
    b = Base()
    s = size(LOADS[2], b)
    assert s.problems(b) == []
    assert s.hours > 3
    assert max(s.accel_nm, s.ramp_nm) < b.motor_nm


def test_a_heavier_load_drives_shorter_and_tips_sooner():
    light, heavy = size(LOADS[1]), size(LOADS[4])
    assert heavy.hours < light.hours
    assert heavy.tips_forward_at < light.tips_forward_at
    assert heavy.accel_nm > light.accel_nm


def test_a_load_set_too_far_back_is_reported():
    b = Base()
    back = size(Load("back", 32, 0.44, from_rear=0.2), b)
    assert back.tips_back_at < size(LOADS[2], b).tips_back_at
    assert "could tip back when starting" in back.problems(b)


def test_bigger_casters_climb_a_higher_edge():
    assert size(LOADS[2], Base(caster_r=0.0625)).sill_mm > size(LOADS[2]).sill_mm
    assert sill_force(100, 0.04, 0.04) == math.inf
    assert sill_force(100, 0.04, 0.01) > sill_force(100, 0.04, 0.005) > 0


def test_a_rough_floor_costs_battery():
    assert size(LOADS[2], Base(rolling=0.06)).hours < size(LOADS[2]).hours
