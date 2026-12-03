from dataclasses import replace

import pytest
from simpo_carrier.sim import SimulatedMotors
from simpo_lifter.sim import DT
from simpo_lifter.stability import assess
from simpo_trolley.__main__ import CROP_BOTTOM, CROP_TOP, scan_row
from simpo_trolley.geometry import (
    DRUM_R,
    GUIDE_H,
    GUIDE_RATED_N,
    GUIDE_ROLLER_Z,
    ON_FLOOR,
    ON_RAIL,
    PIPE_TOP,
    RAIL_RISE,
    ROLLER_R,
    TYRE_R,
    guide_force,
    lean_in_guide_deg,
    tyre_clearance_over_supports,
)
from simpo_trolley.rail import END_MARGIN, MAX_ACCEL, MAX_SPEED, RailDrive
from simpo_trolley.scout import Camera, estimate_minutes, pass_heights, rail_speed_for
from simpo_trolley.sim import RailWorld


def drive(world, seconds):
    for _ in range(round(seconds / DT)):
        world.cycle()


def test_on_the_rail_the_tyres_hang_clear_of_floor_and_pipe_supports():
    assert RAIL_RISE == pytest.approx(PIPE_TOP + DRUM_R - TYRE_R)
    assert tyre_clearance_over_supports() > 0.015
    # The drums and front rollers hang the same distance above the floor when off the rail,
    # so the trolley rises level as it drives on.
    assert TYRE_R - DRUM_R == pytest.approx(PIPE_TOP - RAIL_RISE)
    assert ROLLER_R < TYRE_R


def test_rail_drive_refuses_to_move_until_it_has_seen_a_marker():
    rail = RailDrive(SimulatedMotors(), rail_length=12.0)
    assert rail.go_to(5.0) == "position on the rail is not known"
    rail.marker_seen(0.75)
    assert rail.go_to(5.0) is None


def test_rail_drive_keeps_the_trolley_off_both_ends():
    rail = RailDrive(SimulatedMotors(), rail_length=12.0)
    rail.marker_seen(0.75)
    assert "outside" in rail.go_to(12.0 - END_MARGIN + 0.1)
    assert "outside" in rail.go_to(0.2)


def test_trolley_reaches_its_target_within_speed_and_acceleration_limits():
    world = RailWorld(slip=0.0)
    world.rail.go_to(8.0)
    last, fastest = 0.0, 0.0
    for _ in range(round(40 / DT)):
        world.cycle()
        assert abs(world.rail.speed - last) <= MAX_ACCEL * DT + 1e-9
        last, fastest = world.rail.speed, max(fastest, abs(world.rail.speed))
    assert fastest == pytest.approx(MAX_SPEED)
    assert not world.rail.busy
    assert world.true_position == pytest.approx(8.0, abs=0.01)


def test_markers_correct_the_count_when_the_drums_slip():
    world = RailWorld(slip=0.05)
    world.rail.go_to(10.0)
    drive(world, 60)
    # The last marker passed was at 9 m, so only the final metre's slip remains.
    assert world.true_position == pytest.approx(10.0, abs=0.08)
    blind = RailWorld(slip=0.05, marker_every=100.0)
    blind.rail.go_to(10.0)
    drive(blind, 60)
    assert blind.true_position < 9.6


def test_a_marker_that_disagrees_too_much_stops_the_trolley():
    world = RailWorld(slip=0.25)
    world.rail.go_to(10.0)
    drive(world, 60)
    assert "disagrees" in world.rail.fault
    assert world.rail.speed == 0
    world.rail.reset()
    assert world.rail.go_to(5.0) == "position on the rail is not known"


def test_end_switch_stops_the_trolley_before_the_end_of_the_rail():
    world = RailWorld(slip=0.0)
    world.rail.rail_length = 20.0  # it believes the rail is longer than it is
    world.rail.go_to(15.0)
    drive(world, 80)
    assert world.rail.fault == "end of rail switch"
    assert not world.crash


def test_emergency_stop_halts_the_trolley():
    world = RailWorld()
    world.rail.go_to(8.0)
    drive(world, 5)
    world.rail.step(DT, estop=True)
    assert world.rail.fault == "emergency stop" and world.rail.speed == 0


def test_camera_heights_cover_the_crop_with_overlap():
    camera = Camera()
    heights = pass_heights(CROP_BOTTOM, CROP_TOP, camera)
    half = camera.covers(camera.vertical_fov_deg) / 2
    assert heights[0] - half <= CROP_BOTTOM + 1e-9
    assert heights[-1] + half >= CROP_TOP - 1e-9
    for low, high in zip(heights, heights[1:], strict=False):
        assert high - low <= camera.height_step + 1e-9
    assert ON_RAIL.lift_min <= heights[0] and heights[-1] <= ON_RAIL.lift_max


def test_the_top_of_a_high_wire_crop_is_beyond_the_mast():
    with pytest.raises(ValueError, match="the mast reaches"):
        pass_heights(1.0, 4.5, Camera())


def test_trolley_is_steadier_on_the_rail_than_on_the_floor_and_slows_with_the_mast_up():
    floor = assess(ON_FLOOR.lift_max, ON_FLOOR.rated_load, ON_FLOOR)
    rail = assess(ON_RAIL.lift_max, ON_RAIL.rated_load, ON_RAIL)
    assert rail.smallest_margin > floor.smallest_margin
    assert rail.tipping_angle_deg() > 18
    assert rail_speed_for(ON_RAIL.lift_max) < rail_speed_for(ON_RAIL.travel_height) <= MAX_SPEED


def test_a_heavier_tool_high_up_makes_the_trolley_easier_to_tip():
    heavy = replace(ON_RAIL, rated_load=10.0)
    light = assess(ON_RAIL.lift_max, ON_RAIL.rated_load, ON_RAIL)
    assert assess(heavy.lift_max, 10.0, heavy).tipping_angle_deg() < light.tipping_angle_deg()


def test_scan_photographs_every_height_along_the_whole_row_and_returns():
    world, scout, pictures, heights = scan_row()
    assert scout.done and not world.crash
    run = world.rail_length - 2 * END_MARGIN
    per_pass = run / Camera().picture_spacing
    assert len(pictures) == pytest.approx(len(heights) * per_pass, abs=len(heights) * 2)
    for height in heights:
        at = sorted(p for p, h in pictures if h == pytest.approx(height, abs=0.01))
        assert at[0] < END_MARGIN + 0.4 and at[-1] > world.rail_length - END_MARGIN - 0.4
        assert (
            max(b - a for a, b in zip(at, at[1:], strict=False)) < Camera().picture_spacing + 0.02
        )
    assert world.true_position == pytest.approx(END_MARGIN, abs=0.15)
    assert world.lift_motor.true_height == pytest.approx(ON_RAIL.travel_height, abs=0.005)


def test_time_estimate_is_close_to_the_simulated_scan():
    world, _, _, heights = scan_row()
    assert estimate_minutes(world.rail_length, heights) == pytest.approx(world.time / 60, rel=0.35)


def test_overhead_guide_keeps_the_lean_far_below_the_tipping_angle():
    top = assess(ON_RAIL.lift_max, ON_RAIL.rated_load, ON_RAIL)
    assert lean_in_guide_deg() < 0.5
    assert lean_in_guide_deg() < top.tipping_angle_deg() / 20
    # the guide is over heads and over everything the mast carries
    assert GUIDE_H > 2.2
    assert GUIDE_ROLLER_Z > ON_RAIL.lift_max + ON_RAIL.load_above


def test_guide_roller_carries_a_snagged_plant_or_a_leaning_person_within_its_rating():
    top = assess(ON_RAIL.lift_max, ON_RAIL.rated_load, ON_RAIL)
    lean = lean_in_guide_deg()
    assert guide_force(0, 0, lean, top.mass, top.cg_z) < 5
    assert guide_force(100, 2.4, lean, top.mass, top.cg_z) < GUIDE_RATED_N
    assert guide_force(200, 1.5, lean, top.mass, top.cg_z) < GUIDE_RATED_N
    # a push low down loads the guide less than the same push high up
    assert guide_force(100, 0.5) < guide_force(100, 2.4) < 100
