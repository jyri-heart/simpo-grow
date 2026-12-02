import math
from dataclasses import replace

import pytest
from simpo_lifter.stability import assess, may_lift
from simpo_tender.__main__ import collect
from simpo_tender.arm import ARM, Joints
from simpo_tender.geometry import RACK, TENDER, shelf_seat
from simpo_tender.sim import TenderWorld
from simpo_tender.tending import (
    FOLDED,
    LIFT_OUT,
    Move,
    Unreachable,
    check,
    column_height_for,
    transfer,
)


def test_straight_arm_reaches_the_sum_of_its_links():
    out, up = ARM.position(Joints(0.0, 0.0, 0.0))
    assert out == pytest.approx(ARM.upper + ARM.fore + ARM.hand)
    assert up == pytest.approx(ARM.shoulder_height)


@pytest.mark.parametrize(
    ("out", "up", "pitch"),
    [(0.30, 0.09, 0.0), (0.24, 0.15, 0.0), (0.33, 0.12, 0.0), (0.18, 0.02, -math.pi / 2)],
)
def test_joint_angles_put_the_fingertips_where_asked(out, up, pitch):
    joints = ARM.joints_for(out, up, pitch)
    assert joints is not None
    assert ARM.position(joints) == pytest.approx((out, up))
    assert joints.pitch == pytest.approx(pitch)
    assert joints.elbow <= 0  # elbow up


def test_points_beyond_the_working_reach_or_inside_the_fold_have_no_solution():
    assert ARM.joints_for(ARM.working_reach + 0.01, ARM.shoulder_height) is None
    assert ARM.joints_for(ARM.upper + ARM.fore + ARM.hand, ARM.shoulder_height) is None
    assert ARM.joints_for(0.10, ARM.shoulder_height) is None


def test_near_rows_of_both_tiers_are_reachable_and_far_rows_are_not():
    for tier in (0, 1):
        check(shelf_seat(tier, 0))
        with pytest.raises(Unreachable, match="beyond the arm's working reach"):
            check(shelf_seat(tier, 1))


def test_every_rack_seat_is_reachable_and_clear_of_the_column():
    for seat in RACK:
        check(seat)
        # The column stands 0.03 m behind and 0.12 m to the right of the arm's axis. The
        # arm's path to the seat must pass it with room for the hand.
        to_column = (-0.03, -0.12)
        clearance = abs(to_column[0] * math.sin(seat.pan) - to_column[1] * math.cos(seat.pan))
        assert clearance > 0.06


def test_a_shelf_too_high_for_the_column_is_refused():
    seat = replace(shelf_seat(1, 0), height=1.60)
    with pytest.raises(Unreachable, match="outside the column's travel"):
        column_height_for(seat)


def test_column_leaves_room_to_lift_a_pot_out_at_the_upper_tier():
    column = column_height_for(shelf_seat(1, 0))
    assert TENDER.lift_min <= column <= TENDER.lift_max - LIFT_OUT


def test_rear_stop_is_what_keeps_the_tender_from_tipping_backwards():
    with_stop = assess(TENDER.lift_max, TENDER.rated_load, TENDER)
    without = assess(TENDER.lift_max, TENDER.rated_load, replace(TENDER, rear_stop_x=None))
    assert without.backward_margin < 0.12 < with_stop.backward_margin
    assert with_stop.tipping_angle_deg() > 20
    assert may_lift(TENDER.rated_load, TENDER.lift_max, TENDER) is None


def test_pot_goes_from_the_shelf_to_the_rack_and_back():
    world, controller, trace = collect()
    site = shelf_seat(1, 0)
    assert controller.done and not world.crash
    assert world.pots[site] and not any(world.pots[seat] for seat in RACK)
    assert not world.held
    assert any(held for *_, held in trace)


def test_hand_ends_folded_and_never_leaves_the_working_reach():
    world, _, trace = collect()
    out, up = ARM.position(world.joints)
    assert (out, up) == pytest.approx(FOLDED, abs=0.005)
    for _, column, across, along, height, _ in trace:
        assert math.hypot(across, along) <= ARM.working_reach + 0.005
        assert height - column <= 0.30


def test_all_rack_seats_can_be_filled_from_the_lower_tier():
    site = shelf_seat(0, 0)
    world = TenderWorld({site: True, **dict.fromkeys(RACK, False)})
    for seat in RACK:
        world.pots[site] = True
        assert world.run(transfer(site, seat)).done, world.crash
    assert all(world.pots[seat] for seat in RACK)


def test_moving_a_pot_sideways_in_its_hole_is_a_crash_in_the_simulator():
    site = shelf_seat(0, 0)
    world = TenderWorld({site: True})
    column = column_height_for(site)
    up = site.height - column
    world.run(
        [
            Move("column", column),
            Move("pan", site.pan),
            Move("hand", site.out, up),
            Move("grip", 1.0),
            Move("hand", site.out - 0.05, up),  # pulled back without lifting first
        ]
    )
    assert world.crash and "sideways" in world.crash


def test_letting_go_in_mid_air_is_a_crash_in_the_simulator():
    site = shelf_seat(0, 0)
    world = TenderWorld({site: True, RACK[0]: False})
    moves = transfer(site, RACK[0])
    last_grip = max(i for i, move in enumerate(moves) if move.kind == "grip")
    del moves[last_grip - 1]  # skip lowering the pot into the rack
    world.run(moves)
    assert world.crash == "let go of a pot that was not seated"


def test_arm_stops_when_the_column_faults():
    site = shelf_seat(0, 0)
    world = TenderWorld({site: True, RACK[0]: False})
    world.run([])
    world.lift.fault = "top limit switch"
    controller = world.run(transfer(site, RACK[0]), timeout=5)
    assert controller.failed == "top limit switch"
    assert not world.held
