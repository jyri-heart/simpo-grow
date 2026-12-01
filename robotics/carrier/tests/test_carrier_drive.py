import math

import pytest
from simpo_carrier.__main__ import ROUTE, drive_route
from simpo_carrier.base import CARRIER, Base
from simpo_carrier.kinematics import Pose, Twist, wrap_angle
from simpo_carrier.limits import Limits
from simpo_carrier.navigate import GoTo
from simpo_carrier.safety import COMMAND_TIMEOUT_S, FLEET_TIMEOUT_S, Safety
from simpo_carrier.sim import SimulatedMotors, World

DT = 0.02


def test_wheel_speeds_and_body_velocity_are_inverses():
    for twist in (Twist(0.5, 0.0), Twist(0.0, 1.0), Twist(0.3, -0.7), Twist(-0.2, 0.4)):
        back = CARRIER.twist(*CARRIER.wheel_speeds(twist))
        assert back.linear == pytest.approx(twist.linear)
        assert back.angular == pytest.approx(twist.angular)


def test_turning_left_means_the_right_wheel_is_faster():
    left, right = CARRIER.wheel_speeds(Twist(0.3, 0.8))
    assert right > left > 0


def test_one_wheel_turn_moves_one_circumference():
    pose = CARRIER.advance(Pose(), 2 * math.pi, 2 * math.pi)
    assert pose.x == pytest.approx(2 * math.pi * CARRIER.wheel_radius)
    assert pose.y == pytest.approx(0)
    assert pose.heading == pytest.approx(0)


def test_opposite_wheel_turns_spin_on_the_spot():
    quarter = (math.pi / 2) * (CARRIER.track / 2) / CARRIER.wheel_radius
    pose = CARRIER.advance(Pose(1, 2, 0), -quarter, quarter)
    assert (pose.x, pose.y) == pytest.approx((1, 2))
    assert pose.heading == pytest.approx(math.pi / 2)


def test_driving_a_full_circle_returns_to_the_start():
    left, right = CARRIER.wheel_speeds(Twist(0.4, 0.5))
    pose = Pose()
    steps = round(2 * math.pi / 0.5 / DT)
    for _ in range(steps):
        pose = CARRIER.advance(pose, left * DT, right * DT)
    assert math.hypot(pose.x, pose.y) < 0.01
    assert abs(wrap_angle(pose.heading)) < 0.01


def test_limits_clamp_speed_and_ramp_acceleration():
    limits = Limits()
    first = limits.ramp(Twist(), Twist(5.0, -9.0), DT)
    assert first.linear == pytest.approx(limits.max_linear_accel * DT)
    assert first.angular == pytest.approx(-limits.max_angular_accel * DT)
    velocity = Twist()
    for _ in range(1000):
        velocity = limits.ramp(velocity, Twist(5.0, -9.0), DT)
    assert velocity == Twist(limits.max_linear, -limits.max_angular)


def test_robot_stops_when_commands_stop_arriving():
    safety = Safety()
    assert safety.stop_reason(0.0) == "no recent command"
    safety.command_received(1.0)
    assert safety.stop_reason(1.0 + COMMAND_TIMEOUT_S / 2) is None
    assert safety.stop_reason(1.0 + COMMAND_TIMEOUT_S * 2) == "no recent command"


def test_emergency_stop_stays_until_reset_and_cannot_be_reset_while_pressed():
    safety = Safety()
    safety.command_received(0.0)
    safety.update(estop_pressed=True, bumper_pressed=False)
    safety.update(estop_pressed=False, bumper_pressed=False)
    assert safety.stop_reason(0.1) == "emergency stop"  # releasing the button is not enough
    assert not safety.reset(estop_pressed=True, bumper_pressed=False)
    assert safety.stop_reason(0.1) == "emergency stop"
    assert safety.reset(estop_pressed=False, bumper_pressed=False)
    assert safety.stop_reason(0.1) is None


def test_bumper_latches_and_emergency_stop_takes_priority():
    safety = Safety()
    safety.command_received(0.0)
    safety.update(estop_pressed=False, bumper_pressed=True)
    assert safety.stop_reason(0.1) == "bumper"
    safety.update(estop_pressed=True, bumper_pressed=True)
    assert safety.stop_reason(0.1) == "emergency stop"


def test_losing_the_fleet_manager_pauses_and_resumes_without_a_reset():
    safety = Safety(require_fleet=True)
    safety.command_received(10.0)
    assert safety.stop_reason(10.0) == "fleet manager not heard"
    safety.fleet_heard(10.0)
    assert safety.stop_reason(10.1) is None
    safety.command_received(10.0 + FLEET_TIMEOUT_S + 1)
    assert safety.stop_reason(10.0 + FLEET_TIMEOUT_S + 1) == "fleet manager not heard"
    safety.fleet_heard(10.0 + FLEET_TIMEOUT_S + 1)
    assert safety.stop_reason(10.0 + FLEET_TIMEOUT_S + 1) is None


def run(base, motors, seconds, twist=None, start=0.0, **switches):
    time = start
    reason = None
    for _ in range(round(seconds / DT)):
        if twist is not None:
            base.command(twist, time)
        reason = base.step(time, DT, **switches)
        motors.advance(DT)
        time += DT
    return time, reason


def test_base_tracks_its_position_from_the_wheels():
    motors = SimulatedMotors()
    base = Base(motors)
    time, reason = run(base, motors, 5.0, Twist(0.5, 0.0))
    assert reason is None
    time, _ = run(base, motors, 3.0, start=time)  # no more commands: it must coast to a stop
    travelled = motors.left_angle * CARRIER.wheel_radius
    assert travelled > 2.0
    assert base.pose.x == pytest.approx(travelled, abs=1e-6)
    assert base.pose.y == pytest.approx(0, abs=1e-6)
    assert abs(motors.left_speed) < 1e-3


def test_base_halts_at_once_on_emergency_stop_and_stays_halted():
    motors = SimulatedMotors()
    base = Base(motors)
    time, _ = run(base, motors, 3.0, Twist(0.8, 0.0))
    assert base.velocity.linear == pytest.approx(0.8)
    reason = base.step(time, DT, estop=True)
    assert reason == "emergency stop"
    assert base.velocity == Twist()  # no ramp: the command drops to zero in one cycle
    time, reason = run(base, motors, 1.0, Twist(0.8, 0.0), start=time)
    assert reason == "emergency stop"
    assert base.velocity == Twist()
    assert base.safety.reset(estop_pressed=False, bumper_pressed=False)
    _, reason = run(base, motors, 1.0, Twist(0.8, 0.0), start=time)
    assert reason is None and base.velocity.linear > 0.5


def test_controller_turns_towards_a_goal_behind_it_before_driving():
    controller = GoTo()
    twist = controller.twist(Pose(0, 0, 0), (-1.0, 0.0))
    assert twist.linear == 0 and twist.angular != 0
    assert controller.twist(Pose(0, 0, 0), (0.01, 0.0)) == Twist()


def test_simulated_carrier_follows_a_route_around_a_room():
    world, trace = drive_route()
    assert math.hypot(world.true_pose.x - ROUTE[-1][0], world.true_pose.y - ROUTE[-1][1]) < 0.05
    assert world.time < 60
    for goal in ROUTE:
        assert min(math.hypot(x - goal[0], y - goal[1]) for _, x, y in trace) < 0.05
    assert all(0 < x < world.width and 0 < y < world.depth for _, x, y in trace)


def test_driving_into_a_wall_trips_the_bumper_and_stops_the_wheels():
    world = World()
    base = world.base()
    reason = None
    while world.time < 20 and reason != "bumper":
        base.command(Twist(0.8, 0.0), world.time)
        reason = base.step(world.time, DT, bumper=world.touching_wall())
        world.advance(DT)
    assert reason == "bumper"
    stopped_at = world.true_pose
    for _ in range(100):
        base.command(Twist(0.8, 0.0), world.time)
        base.step(world.time, DT, bumper=world.touching_wall())
        world.advance(DT)
    assert abs(world.motors.left_speed) < 0.01
    assert world.true_pose.x == pytest.approx(stopped_at.x, abs=0.05)
