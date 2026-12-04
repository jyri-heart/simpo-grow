import math
from dataclasses import replace

import pytest
from simpo_crane.crane import Crane, day, slots, station, times, travel_time
from simpo_crane.layout import BASE, FLOOR_ROBOTS, VARIANTS, Module, table


def test_base_module_matches_the_site_concept():
    assert BASE.rack_d == pytest.approx(1.3)
    assert BASE.aisle_w == pytest.approx(1.5)
    assert BASE.width == pytest.approx(4.1)
    assert BASE.length == pytest.approx(34.0)
    assert BASE.hall_h == pytest.approx(7.5)
    assert BASE.trays == 288
    assert BASE.sites == 20736
    assert BASE.canopy_per_floor == pytest.approx(6.0, abs=0.1)
    assert BASE.aisle_share == pytest.approx(0.37, abs=0.01)


def test_free_driving_robots_between_racks_use_the_floor_five_times_worse():
    assert FLOOR_ROBOTS.aisle_w == pytest.approx(3.1)
    assert FLOOR_ROBOTS.rack_d == pytest.approx(0.62)
    assert FLOOR_ROBOTS.floor == pytest.approx(BASE.floor, rel=0.1)
    assert BASE.sites_per_floor / FLOOR_ROBOTS.sites_per_floor > 4.5


def test_height_adds_plants_without_adding_floor():
    tall = replace(BASE, levels=16)
    assert tall.floor == BASE.floor
    assert tall.sites_per_floor == pytest.approx(BASE.sites_per_floor * 16 / 12)
    assert tall.hall_h == pytest.approx(9.5)


def test_two_trays_deep_shrinks_the_share_of_aisle():
    deep = replace(BASE, depth_trays=2)
    assert deep.aisle_share == pytest.approx(1.5 / 6.5)
    assert 1.2 < deep.sites_per_floor / BASE.sites_per_floor < 1.3


def test_narrow_trays_narrow_the_aisle_but_do_not_help():
    narrow = replace(BASE, tray_d=0.8)
    assert narrow.aisle_w < BASE.aisle_w
    assert narrow.sites_per_floor < BASE.sites_per_floor


def test_table_lists_every_variant_against_the_present_concept():
    text = table()
    assert len(text.splitlines()) == len(VARIANTS) + 1
    assert "1.00x" in text


def test_travel_time_for_short_and_long_moves():
    assert travel_time(0, 2, 0.5) == 0
    # too short to reach full speed: all speeding up and slowing down
    assert travel_time(2, 2, 0.5) == pytest.approx(2 * math.sqrt(2 / 0.5))
    # long: cruise time plus one ramp
    assert travel_time(20, 2, 0.5) == pytest.approx(20 / 2 + 2 / 0.5)
    assert travel_time(-20, 2, 0.5) == travel_time(20, 2, 0.5)
    # the two formulas agree where they meet
    assert travel_time(8, 2, 0.5) == pytest.approx(2 * math.sqrt(8 / 0.5))


def test_crane_moves_along_and_up_at_once_and_the_slower_axis_counts():
    crane = Crane()
    along = crane.move((0, 0), (20, 0))
    up = crane.move((0, 0), (0, 5))
    assert crane.move((0, 0), (20, 5)) == pytest.approx(max(along, up))


def test_every_slot_is_inside_the_rack():
    places = slots(BASE)
    assert len(places) == BASE.levels * BASE.positions
    assert min(x for x, _ in places) > 0
    assert max(x for x, _ in places) < BASE.length - BASE.work_cell_l
    assert max(z for _, z in places) < BASE.hall_h - 1
    assert station(BASE)[0] < 0


def test_swapping_two_trays_in_one_trip_beats_two_separate_trips():
    t = times()
    assert t.fetch_s < t.swap_s < 2 * t.fetch_s
    assert t.longest_fetch_s > t.fetch_s
    assert 20 < t.swaps_per_hour < 60


def test_a_faster_crane_and_a_shorter_aisle_are_quicker():
    assert times(BASE, Crane(travel_speed=3.0, travel_accel=0.5)).swap_s < times().swap_s
    assert times(replace(BASE, positions=6)).swap_s < times().swap_s
    assert times(replace(BASE, positions=24)).swap_s > times().swap_s


def test_two_trays_deep_costs_crane_time():
    deep = times(replace(BASE, depth_trays=2))
    assert deep.swap_s > times().swap_s * 1.3


def test_the_work_cell_not_the_crane_limits_a_day():
    one = day(stations=1)
    assert one.visits == pytest.approx(288 * 6 / 35)
    assert one.crane_hours < 2
    assert one.cell_hours > 4 * one.crane_hours
    assert one.hours == pytest.approx(one.crane_hours + one.cell_hours)
    two = day(stations=2)
    assert two.hours == pytest.approx(one.cell_hours / 2)
    assert two.fits


def test_looking_at_every_tray_every_day_needs_many_stations_or_no_trip_at_all():
    daily = day(visits_per_cycle=35, stations=1)
    assert not daily.fits
    assert day(visits_per_cycle=35, stations=6).fits
    # the crane alone would manage it
    assert daily.crane_hours < 12


def test_module_properties_stay_consistent_for_any_shape():
    for m in VARIANTS:
        assert isinstance(m, Module)
        assert 0 < m.aisle_share < 1
        assert 0 < m.growing_share < 1
        assert m.sites == m.trays * m.tray_sites
        assert m.sites_per_volume > 0


def test_fit_out_needs_one_cassette_more_than_trays_in_every_column():
    from simpo_crane.build import plan

    p = plan(BASE)
    assert p.trays == BASE.trays
    assert p.cassettes == BASE.trays + 2 * BASE.positions


def test_a_cassette_is_lighter_than_a_full_tray():
    from simpo_crane.cassette import TRAY_FULL_KG, Frame

    assert 20 < Frame().mass(BASE) < TRAY_FULL_KG / 2


def test_tube_section_values_match_hand_calculation():
    from simpo_crane.cassette import Tube

    tube = Tube(60, 40, 2)
    assert tube.area == pytest.approx(384)
    assert tube.inertia == pytest.approx((40 * 60**3 - 36 * 56**3) / 12)
    assert tube.kg_per_m == pytest.approx(3.01, abs=0.01)


def test_the_chosen_frame_is_stiff_and_strong_enough():
    from simpo_crane.cassette import check

    c = check()
    assert c.ok()
    assert c.sag_mm < 5 and c.safety > 3
    assert check(tray_kg=150).sag_mm > c.sag_mm


def test_a_deeper_beam_sags_less_and_aluminium_more_than_steel():
    from simpo_crane.cassette import ALUMINIUM, Frame, Tube, check

    assert check(Frame(beam=Tube(80, 40, 2))).sag_mm < check(Frame(beam=Tube(60, 40, 2))).sag_mm
    soft = check(Frame(beam=Tube(60, 40, 2, ALUMINIUM)))
    assert soft.sag_mm > 2.5 * check().sag_mm
    assert not check(Frame(beam=Tube(40, 40, 2))).ok()


def test_the_crane_saves_hand_work_but_people_still_build_the_frame():
    from simpo_crane.build import plan

    p = plan(BASE)
    assert 0 < p.hand_h < p.all_by_hand_h
    assert 0.2 < p.robot_share < 0.8
    assert p.saved_h == pytest.approx(p.all_by_hand_h - p.hand_h)


def test_slower_placing_and_a_taller_rack_take_the_crane_longer():
    from dataclasses import replace

    from simpo_crane.build import Build, plan

    base = plan(BASE)
    assert plan(BASE, build=Build(set_s=90)).crane_h > base.crane_h
    assert plan(replace(BASE, levels=16)).crane_h > base.crane_h


def test_too_few_carrier_loads_make_supply_the_limit():
    from simpo_crane.build import Build, plan

    slow = plan(BASE, build=Build(stack=1, carrier_trip_s=900))
    assert slow.supply_h > slow.crane_h
    assert slow.days > plan(BASE).days


def test_changing_aisle_takes_longer_the_further_it_is():
    from simpo_crane.transfer import TransferCar

    car = TransferCar()
    assert car.change_s(0, BASE, Crane()) == 0
    assert 60 < car.change_s(1, BASE, Crane()) < car.change_s(3, BASE, Crane()) < 300


def test_a_shared_crane_does_every_visit_in_every_aisle():
    from simpo_crane.transfer import shift

    one, four = shift(1), shift(4)
    assert four.visits == 4 * one.visits
    assert one.changes == 0 and four.changes > 0
    assert four.crane_moving_h == pytest.approx(4 * one.crane_moving_h, rel=0.05)
    assert four.hours > one.hours


def test_one_aisle_alone_matches_the_work_cell_estimate():
    from simpo_crane.transfer import shift

    s = shift(1)
    # two stations, ten minutes a tray: the cell needs about four hours and sets the pace
    assert s.hours == pytest.approx(day(BASE, stations=2).hours, rel=0.1)


def test_one_crane_can_serve_a_hall_but_not_daily_inspection():
    from simpo_crane.transfer import most_aisles

    assert most_aisles() >= 4
    assert most_aisles(visits_per_cycle=35) <= 2
    assert most_aisles(visits_per_cycle=35 / 3) < most_aisles()


def test_a_slower_car_costs_time():
    from simpo_crane.transfer import TransferCar, shift

    slow = shift(4, car=TransferCar(speed=0.1, lock_s=60))
    assert slow.changing_h > shift(4).changing_h
