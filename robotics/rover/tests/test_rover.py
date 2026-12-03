import math
from dataclasses import replace
from pathlib import Path

import pytest
from simpo_rover import boxtest
from simpo_rover.__main__ import PATH
from simpo_rover.geometry import ROVER
from simpo_rover.handover import MAX_TRIES, OPEN_S, WAIT_S, Lid
from simpo_rover.rules import violations
from simpo_rover.sim import DT, Leg, Recipient, Trip
from simpo_rover.supervisor import STOP_WITHIN_M, Supervisor, speed_for_slope
from simpo_rover.thermal import COLD_LIMIT, HOT_LIMIT, THERMOBOX, WATER_HEAT


def test_the_design_is_inside_the_limits_for_a_light_goods_carrier():
    assert violations(ROVER.spec()) == []


def test_going_faster_than_walking_pace_halves_the_mass_limit():
    fast = replace(ROVER.spec(), top_speed=2.5)
    assert any("35 kg" in v for v in violations(fast))


def test_four_motors_would_break_the_power_limit_and_rear_brakes_alone_are_refused():
    spec = replace(ROVER.spec(), motor_power=1400, brakes_on_front_wheels=False)
    found = violations(spec)
    assert any("1000 W" in v for v in found)
    assert any("rear wheels only" in v for v in found)


def test_most_of_the_weight_is_on_the_wheels_that_drive_and_brake():
    assert 0.6 < ROVER.front_share(ROVER.rated_load) < 0.75
    assert ROVER.front_share(0) > ROVER.front_share(ROVER.rated_load)


def test_it_would_slide_long_before_it_tips():
    for angle in ROVER.tipping_angles(ROVER.rated_load).values():
        assert angle > 30


def test_facing_uphill_holds_worse_than_facing_downhill():
    load = ROVER.rated_load
    for grip in (0.25, 0.4):
        assert ROVER.holding_slope(load, grip, "uphill") < ROVER.holding_slope(
            load, grip, "downhill"
        )


def test_on_ice_it_cannot_hold_on_an_ordinary_ramp():
    assert ROVER.holding_slope(ROVER.rated_load, 0.1, "uphill") < 5
    assert ROVER.holding_slope(ROVER.rated_load, 0.4, "uphill") > 10


def test_the_brakes_are_too_weak_to_pitch_it_over_even_down_a_steep_path():
    for slope in (0.0, 5.0, 10.0):
        hardest = ROVER.brake_force * 9.81
        assert hardest < 0.75 * (
            ROVER.nose_over_braking(ROVER.rated_load, slope) + 9.81 * math.sin(math.radians(slope))
        )


def test_speed_is_cut_where_it_could_not_stop_in_time():
    load = ROVER.rated_load
    assert speed_for_slope(ROVER, load, 0.0) == ROVER.top_speed
    slow = speed_for_slope(ROVER, load, 5.0, grip=0.15)
    assert 0 < slow < ROVER.top_speed
    assert ROVER.stopping_distance(slow, load, 0.15, 5.0) == pytest.approx(STOP_WITHIN_M)
    assert speed_for_slope(ROVER, load, 5.0, grip=0.1) == 0.0


def test_one_meal_alone_cools_in_minutes_and_a_full_box_holds_much_longer():
    one = THERMOBOX.hold_minutes(0.5, 75, -20, HOT_LIMIT)
    full = THERMOBOX.hold_minutes(4.0, 75, -20, HOT_LIMIT)
    assert one < 6
    assert full == pytest.approx(8 * one)
    assert THERMOBOX.hold_minutes(0.5, 75, -20, HOT_LIMIT, ballast_kg=2.0) > 4 * one


def test_chilled_food_needs_ice_in_summer():
    bare = THERMOBOX.hold_minutes(0.5, 3, 25, COLD_LIMIT)
    iced = THERMOBOX.hold_minutes(0.5, 3, 25, COLD_LIMIT, ice_kg=0.5)
    assert bare < 5
    assert iced > 60


def test_food_that_is_already_on_the_safe_side_of_the_weather_holds_for_ever():
    assert THERMOBOX.hold_minutes(1.0, 3, -5, COLD_LIMIT) == math.inf
    assert THERMOBOX.hold_minutes(1.0, 55, 20, HOT_LIMIT) == 0.0


def test_lid_opens_only_with_the_right_code_and_locks_again_when_closed():
    lid = Lid()
    lid.arrive("4271")
    assert not lid.key("1111")
    assert lid.locked and lid.may_depart() == "still waiting for the recipient"
    assert lid.key("4271")
    lid.step(DT, lid_open=True, moving=False)
    assert lid.may_depart() == "the lid is open"
    lid.step(DT, lid_open=False, moving=False)
    assert lid.outcome == "handed over" and lid.locked and lid.may_depart() is None


def test_three_wrong_codes_lock_the_lid_for_this_stop():
    lid = Lid()
    lid.arrive("4271")
    for _ in range(MAX_TRIES):
        lid.key("0000")
    assert lid.outcome == "locked out"
    assert not lid.key("4271") and lid.locked


def test_rover_leaves_when_nobody_comes_and_calls_for_help_if_the_lid_stays_open():
    lid = Lid()
    lid.arrive("4271")
    for _ in range(round(WAIT_S / DT) + 2):
        lid.step(DT, lid_open=False, moving=False)
    assert lid.outcome == "nobody came" and lid.may_depart() is None

    lid = Lid()
    lid.arrive("4271")
    lid.key("4271")
    for _ in range(round(OPEN_S / DT) + 2):
        lid.step(DT, lid_open=True, moving=False)
    assert lid.alarm == "lid left open" and lid.may_depart()


def test_a_forced_lid_stops_the_rover_until_a_person_resets_it():
    lid, supervisor = Lid(), Supervisor()
    supervisor.link_heard(0.0)
    lid.step(DT, lid_open=True, moving=True)
    assert lid.alarm == "lid forced open"
    supervisor.update(lid_alarm=lid.alarm)
    assert supervisor.speed_limit(0.1, 2.0) == 0.0
    supervisor.update()
    assert supervisor.stop_reason(0.1) == "lid forced open"
    assert supervisor.reset() and supervisor.speed_limit(0.1, 2.0) > 0


def test_stops_latch_but_a_lost_link_only_pauses():
    supervisor = Supervisor()
    assert supervisor.stop_reason(0.0) == "no link to the operator"
    supervisor.link_heard(0.0)
    assert supervisor.stop_reason(1.0) is None
    assert supervisor.stop_reason(3.0) == "no link to the operator"
    supervisor.link_heard(3.0)
    assert supervisor.stop_reason(3.1) is None
    for reading, reason in (
        ({"bumper": True}, "bumper"),
        ({"tilt_deg": 20.0}, "tilted"),
        ({"inside_area": False}, "outside its permitted area"),
        ({"estop": True}, "emergency stop"),
    ):
        supervisor = Supervisor()
        supervisor.link_heard(0.0)
        supervisor.update(**reading)
        supervisor.update()
        assert supervisor.stop_reason(0.1) == reason
    assert not supervisor.reset(estop=True)


def test_a_delivery_arrives_hot_is_handed_over_and_the_rover_comes_home():
    trip = Trip(path=PATH)
    assert trip.run() == "handed over"
    assert trip.arrived_hot
    assert trip.position == pytest.approx(0.0, abs=0.01)
    assert trip.length / ROVER.top_speed < trip.time / 2  # it never beats its top speed


def test_one_meal_on_a_long_cold_trip_arrives_too_cold():
    trip = Trip(path=[Leg(900)], food_kg=0.5, ambient=-20)
    trip.run()
    assert not trip.arrived_hot


def test_wrong_codes_then_the_right_one_still_hands_over_and_nobody_home_brings_it_back():
    assert Trip(path=[Leg(100)], recipient=Recipient(wrong_tries=2)).run() == "handed over"
    assert Trip(path=[Leg(100)], recipient=Recipient(wrong_tries=3)).run() == "locked out"
    trip = Trip(path=[Leg(100)], recipient=Recipient(comes_after=None))
    assert trip.run() == "nobody came"
    assert trip.position == pytest.approx(0.0, abs=0.01)


def test_a_lost_link_pauses_the_trip_and_it_carries_on_when_the_link_returns():
    steady = Trip(path=[Leg(200)])
    steady.run()
    broken = Trip(path=[Leg(200)], link_lost=(30.0, 60.0))
    assert broken.run() == "handed over"
    assert broken.paused > 20
    assert broken.time > steady.time + 20


def cooling_run(loss, kg=0.5, start=75.0, ambient=-5.0, minutes=40, step=2, noise=0.0):
    """The text of a run file for water cooling in a box with the given loss, in W/K."""
    rate = loss / (kg * WATER_HEAT * 1000)
    lines = [
        f"# contents_kg: {kg}",
        f"# ambient_c: {ambient}",
        "# notes: synthetic",
        "minutes,temp_c",
    ]
    for i, minute in enumerate(range(0, minutes + 1, step)):
        wobble = noise * (1 if i % 2 else -1)
        temperature = ambient + (start - ambient) * math.exp(-rate * minute * 60) + wobble
        lines.append(f"{minute},{temperature:.2f}")
    return "\n".join(lines)


def test_a_measured_run_gives_back_the_loss_that_made_it():
    run = boxtest.parse(cooling_run(loss=0.9), "one-portion")
    result = boxtest.analyse(run)
    assert result.loss == pytest.approx(0.9, rel=0.01)
    assert result.fit > 0.999
    assert result.leak_factor == pytest.approx(
        THERMOBOX.leak_factor * 0.9 / THERMOBOX.loss, rel=0.01
    )
    predicted = replace(THERMOBOX, leak_factor=result.leak_factor).hold_minutes(
        0.5, 75, -5, HOT_LIMIT, ballast_kg=0
    )
    # the box model counts food at 3.6 kJ/kg/K and the run was water, hence the ratio
    assert result.crossed_at_min == pytest.approx(predicted * WATER_HEAT / 3.6, rel=0.03)


def test_noisy_readings_still_fit_and_a_run_that_never_crosses_says_so():
    result = boxtest.analyse(boxtest.parse(cooling_run(loss=1.2, noise=0.3)))
    assert result.loss == pytest.approx(1.2, rel=0.05)
    short = boxtest.analyse(boxtest.parse(cooling_run(loss=0.5, kg=4.0, minutes=10)))
    assert short.crossed_at_min is None


def test_chilled_runs_are_judged_against_the_cold_limit():
    run = boxtest.parse(cooling_run(loss=1.0, start=3.0, ambient=24.0, minutes=20, step=1))
    result = boxtest.analyse(run)
    assert result.limit == COLD_LIMIT
    assert result.loss == pytest.approx(1.0, rel=0.02)
    assert 0 < result.crossed_at_min < 10


def test_run_files_with_mistakes_are_refused_with_the_reason():
    with pytest.raises(ValueError, match="contents_kg"):
        boxtest.parse("# ambient_c: 2\nminutes,temp_c\n0,70\n2,68\n4,66")
    with pytest.raises(ValueError, match="line 4"):
        boxtest.parse("# contents_kg: 1\n# ambient_c: 2\n0,70\n2,warm\n4,66")
    with pytest.raises(ValueError, match="increase"):
        boxtest.parse("# contents_kg: 1\n# ambient_c: 2\n0,70\n2,68\n2,66")
    with pytest.raises(ValueError, match="did not drift"):
        boxtest.analyse(boxtest.parse("# contents_kg: 1\n# ambient_c: 2\n0,60\n2,62\n4,64"))


def test_outside_temperature_can_be_logged_per_reading_and_the_template_parses():
    text = "# contents_kg: 0.5\nminutes,temp_c,ambient_c\n0,75,-4\n2,72,-6\n4,69.5,-5"
    assert boxtest.parse(text).ambient == pytest.approx(-5.0)
    template = Path(__file__).parents[3] / "hardware/robots/delivery-rover/box-test/template.csv"
    with pytest.raises(ValueError, match="three readings"):
        boxtest.load(template)


def test_report_flags_a_run_the_one_lump_model_does_not_describe():
    good = boxtest.parse(cooling_run(loss=1.0), "good")
    lines = ["# contents_kg: 0.5", "# ambient_c: -5", "minutes,temp_c"]
    lines += [
        f"{m},{t}" for m, t in [(0, 75), (2, 60), (4, 58), (6, 57), (8, 56.5), (10, 50), (12, 49)]
    ]
    odd = boxtest.parse("\n".join(lines), "odd")
    text = boxtest.report([good, odd])
    assert "poor fit in: odd" in text
    assert "leak_factor=" in text
