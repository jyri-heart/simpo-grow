import pytest
from simpo_lifter.__main__ import HANDOVER, LEVELS, TRAY_KG, move_tray
from simpo_lifter.geometry import LIFTER
from simpo_lifter.handling import pick, place
from simpo_lifter.lift import MAX_ACCEL, MAX_SPEED, Lift
from simpo_lifter.sim import DT, Bay, LifterWorld, SimulatedLiftMotor
from simpo_lifter.stability import CREEP_SPEED, assess, drive_speed_limit, may_lift


def run_lift(lift, motor, seconds, **inputs):
    for _ in range(round(seconds / DT)):
        lift.step(DT, motor.bottom_switch(), **inputs)
        motor.advance(DT)


def homed_lift(**motor_options):
    motor = SimulatedLiftMotor(**motor_options)
    lift = Lift(motor)
    lift.home()
    run_lift(lift, motor, 25)
    assert lift.homed
    return lift, motor


def test_lift_refuses_to_move_before_it_is_homed():
    lift = Lift(SimulatedLiftMotor())
    assert lift.go_to(1.0) == "lift is not homed"


def test_homing_finds_the_bottom_and_sets_the_height():
    lift, motor = homed_lift(true_height=0.7)
    assert motor.true_height == pytest.approx(LIFTER.lift_min, abs=0.002)
    assert lift.height == pytest.approx(LIFTER.lift_min)


def test_lift_reaches_its_target_within_speed_and_acceleration_limits():
    lift, motor = homed_lift()
    assert lift.go_to(1.2) is None
    last, fastest = 0.0, 0.0
    for _ in range(round(20 / DT)):
        lift.step(DT, motor.bottom_switch())
        motor.advance(DT)
        assert abs(lift.speed - last) <= MAX_ACCEL * DT + 1e-9
        last, fastest = lift.speed, max(fastest, abs(lift.speed))
    assert fastest == pytest.approx(MAX_SPEED)
    assert not lift.busy
    assert motor.true_height == pytest.approx(1.2, abs=0.002)


def test_lift_refuses_heights_outside_its_travel_and_loads_over_the_rating():
    lift, _ = homed_lift()
    assert "outside" in lift.go_to(LIFTER.lift_max + 0.1)
    assert "outside" in lift.go_to(0.0)
    assert "rated" in lift.go_to(1.0, load_kg=LIFTER.rated_load + 1)


def test_emergency_stop_halts_the_lift_until_reset_and_homed_again():
    lift, motor = homed_lift()
    lift.go_to(1.0)
    run_lift(lift, motor, 2)
    run_lift(lift, motor, 0.1, estop=True)
    stopped_at = motor.true_height
    run_lift(lift, motor, 1)
    assert motor.true_height == stopped_at
    assert lift.go_to(1.0) == "emergency stop"
    lift.reset()
    assert lift.go_to(1.0) == "lift is not homed"


def test_top_switch_stops_the_lift():
    lift, motor = homed_lift()
    lift.go_to(1.5)
    run_lift(lift, motor, 3)
    run_lift(lift, motor, 0.1, top_switch=True)
    assert lift.fault == "top limit switch"
    assert lift.speed == 0


def test_lost_steps_are_noticed_at_the_bottom_switch():
    lift, motor = homed_lift()
    lift.go_to(1.0)
    run_lift(lift, motor, 15)
    motor.slip = -0.5  # the forks drop further than the steps counted on the way down
    lift.go_to(0.5)
    run_lift(lift, motor, 10)
    lift.go_to(0.3)  # and reach the bottom switch while the count says they are well above it
    run_lift(lift, motor, 10)
    assert lift.fault == "lift position lost"
    assert not lift.homed


def test_centre_of_mass_rises_and_moves_forward_with_a_raised_load():
    low, high = assess(0.3, 0.0), assess(LIFTER.lift_max, LIFTER.rated_load)
    assert high.cg_z > low.cg_z
    assert high.cg_x > low.cg_x
    assert high.mass == pytest.approx(low.mass + LIFTER.rated_load)


def test_rated_load_at_full_height_keeps_the_centre_of_mass_inside_the_footprint():
    s = assess(LIFTER.lift_max, LIFTER.rated_load)
    assert s.smallest_margin > 0.2
    assert s.tipping_angle_deg() > 20
    assert may_lift(LIFTER.rated_load, LIFTER.lift_max) is None


def test_a_narrow_footprint_is_refused():
    from dataclasses import replace

    no_legs = replace(LIFTER, caster_x=0.20, caster_half_track=0.14)
    assert assess(LIFTER.lift_max, LIFTER.rated_load, no_legs).forward_margin < 0
    assert may_lift(LIFTER.rated_load, 1.0, no_legs) == "the robot would be too easy to tip"


def test_drive_speed_is_cut_to_a_creep_when_the_forks_are_raised():
    travelling = drive_speed_limit(LIFTER.travel_height, LIFTER.rated_load, 0.8)
    assert CREEP_SPEED < travelling < 0.8
    assert travelling * 3 < assess(LIFTER.travel_height, LIFTER.rated_load).tipping_speed()
    assert drive_speed_limit(1.0, 0.0, 0.8) == CREEP_SPEED


def test_tray_is_moved_from_the_handover_height_to_the_top_level():
    world, handler, trace = move_tray()
    assert handler.done and not world.crash
    assert world.bay.trays == {HANDOVER: None, LEVELS[0]: None, LEVELS[1]: None, LEVELS[2]: TRAY_KG}
    assert world.on_forks is None
    assert world.driven_in == pytest.approx(0, abs=0.01)
    assert world.motor.true_height == pytest.approx(LIFTER.travel_height, abs=0.003)


def test_base_never_exceeds_the_creep_speed_while_the_forks_are_up():
    world, _, trace = move_tray()
    for (t0, x0, h0, _), (t1, x1, _, _) in zip(trace, trace[1:], strict=False):
        if h0 > LIFTER.travel_height + 0.01:
            assert abs(x1 - x0) / (t1 - t0) <= CREEP_SPEED + 0.01


def test_placing_onto_an_occupied_level_is_a_crash_in_the_simulator():
    world = LifterWorld(Bay({0.5: TRAY_KG, 1.0: TRAY_KG}))
    assert world.run(pick(0.5, TRAY_KG)).done
    world.run(place(1.0, TRAY_KG))
    assert world.crash


def test_handling_stops_when_the_lift_faults():
    world = LifterWorld(Bay({0.5: TRAY_KG}))
    world.motor.slip = 0.0
    world.run([])  # home
    world.lift.fault = "top limit switch"
    handler = world.run(pick(0.5, TRAY_KG), timeout=5)
    assert handler.failed == "top limit switch"
    assert world.driven_in == pytest.approx(0, abs=0.001)
