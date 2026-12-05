from dataclasses import replace

import pytest
from simpo_site.crops import CROPS, crop
from simpo_site.heat import DataCentre, Glasshouse, HallCooling
from simpo_site.kitchen import Kitchen
from simpo_site.site import (
    Site,
    glasshouse_for_all_heat,
    residents_fed,
    rovers_needed,
    simulate,
)
from simpo_site.weather import MONTH_SUN, year


@pytest.fixture(scope="module")
def hours():
    return year()


@pytest.fixture(scope="module")
def base(hours):
    return simulate(Site(), hours)


def test_weather_is_a_whole_year_and_matches_the_monthly_sun(hours):
    assert len(hours) == 8760
    june = sum(h.sun_w for h in hours if h.month == 5) / 1000
    assert june == pytest.approx(MONTH_SUN[5], rel=0.05)
    assert min(h.sun_w for h in hours) == 0


def test_midwinter_is_colder_and_darker_than_midsummer(hours):
    january = [h for h in hours if h.month == 0]
    july = [h for h in hours if h.month == 6]
    assert sum(h.temp_c for h in january) < sum(h.temp_c for h in july)
    assert sum(h.sun_w for h in january) < 0.1 * sum(h.sun_w for h in july)


def test_glasshouse_needs_more_heat_when_colder_and_none_under_strong_sun():
    g = Glasshouse()
    assert g.demand_kw(-25, 0, 0) > g.demand_kw(0, 0, 0) > 0
    assert g.demand_kw(18, 700, 0) == 0
    assert g.demand_kw(-10, 50, 200) == pytest.approx(g.demand_kw(-10, 50, 0) - 200)


def test_heat_pump_adds_its_own_work_to_the_heat():
    with_pump = DataCentre(it_kw=1000, capture=0.5, heat_pump=True, cop=4)
    assert with_pump.captured_kw == 500
    assert with_pump.deliverable_kw == pytest.approx(500 * 4 / 3)
    assert with_pump.electricity_for(400) == pytest.approx(100)
    assert DataCentre(heat_pump=False).electricity_for(400) == 0


def test_cooling_is_nearly_free_in_cold_weather():
    c = HallCooling()
    assert c.electricity_kw(100, -5) < c.electricity_kw(100, 25)


def test_a_crop_under_lamps_costs_the_same_light_per_kilo_whatever_the_area():
    c = crop("lettuce")
    assert c.lamp_kwh_per_kg * c.yearly_kg_per_m2 == pytest.approx(
        c.lamp_kw_per_m2 * c.lit_hours * 365, rel=1e-6
    )


def test_every_crop_has_sane_numbers():
    for c in CROPS.values():
        assert c.space in ("rack", "glasshouse")
        assert 0 < c.lit_hours <= 24 and c.light > 0 and c.g_per_mol > 0
        assert c.keeps_days >= 1


def test_kitchen_day_is_set_by_its_slowest_step():
    k = Kitchen()
    steps = k.steps(350)
    assert k.meals_per_day(350) == min(steps.values())
    assert steps[k.slowest(350)] == k.meals_per_day(350)
    assert Kitchen(lines=2).meals_per_day(350) == pytest.approx(2 * k.meals_per_day(350))


def test_the_year_is_365_days_and_never_serves_more_than_ordered(base):
    assert len(base.days) == 365
    assert all(d.served <= d.wanted + 1e-6 for d in base.days)
    assert 0 < base.served_share <= 1


def test_the_year_starts_in_production_unless_told_to_start_cold(hours, base):
    assert sum(base.days[0].harvest_kg.values()) > 0
    cold = simulate(Site(), hours, cold_start=True)
    assert sum(cold.days[0].harvest_kg.values()) == 0
    assert cold.meals < base.meals


def test_heat_adds_up_every_day(base):
    for d in base.days:
        supplied = d.heat_from_halls_kwh + d.heat_from_dc_kwh + d.heat_short_kwh
        assert supplied == pytest.approx(d.glass_heat_kwh, abs=1e-6)


def test_harvest_is_either_eaten_or_spoiled_or_still_in_store(hours):
    site = Site()
    r = simulate(site, hours)
    eaten = r.meals * site.produce_g_per_meal / 1000
    spoiled = r.total(lambda d: d.spoiled_kg)
    harvest = sum(r.harvest_kg.values())
    # the store at the start and at the end of the year are about the same
    assert eaten + spoiled == pytest.approx(harvest, rel=0.03)


def test_piping_hall_heat_to_the_glasshouse_saves_data_centre_heat(hours, base):
    piped = simulate(replace(Site(), hall_heat_to_glasshouse=True), hours)
    assert piped.total(lambda d: d.heat_from_halls_kwh) > 0
    assert piped.total(lambda d: d.heat_from_dc_kwh) < base.total(lambda d: d.heat_from_dc_kwh)


def test_too_few_delivery_robots_hold_the_site_back(hours):
    r = simulate(replace(Site(), rovers=2), hours)
    assert r.limits.most_common(1)[0][0] == "delivery"
    assert r.served_share < 0.2


def test_a_small_glasshouse_cannot_use_all_the_heat():
    site = Site()
    assert glasshouse_for_all_heat(site) > site.glasshouse.floor_m2
    assert glasshouse_for_all_heat(site, -25) < glasshouse_for_all_heat(site, 0)


def test_more_growing_space_feeds_more_residents():
    small = residents_fed(replace(Site(), modules=2))
    large = residents_fed(replace(Site(), modules=6))
    assert 0 < small < large


def test_rovers_needed_carries_the_meals():
    site = Site()
    n = rovers_needed(site, 3000)
    assert replace(site, rovers=n).deliveries_per_day >= 3000
    assert replace(site, rovers=n - 1).deliveries_per_day < 3000


def test_costs_have_a_low_below_a_high_on_every_line(base):
    from simpo_site.costs import costs

    c = costs(base)
    for line in [*c.building, *c.running, c.upkeep]:
        assert 0 <= line.low <= line.high, line.name
    assert c.build[0] < c.build[1]
    assert c.per_meal_running_only[0] < c.per_meal[0] < c.per_meal[1]


def test_vat_is_added_to_what_is_bought_but_not_to_wages(base):
    from simpo_site.costs import VAT, VAT_FOOD, costs

    c = costs(base)
    v = c.with_vat()
    assert v.build[0] == pytest.approx(c.build[0] * (1 + VAT))
    before = {x.name: x.low for x in c.running}
    after = {x.name: x.low for x in v.running}
    assert after["people"] == before["people"]
    assert after["bought-in food"] == pytest.approx(before["bought-in food"] * (1 + VAT_FOOD))
    assert c.per_meal[1] < v.per_meal[1] < c.per_meal[1] * (1 + VAT)


def test_a_capital_line_is_paid_off_with_interest():
    from simpo_site.costs import Line

    low, high = Line("x", 100.0, 200.0, life_years=10).yearly
    assert 10 < low < 20 and high == pytest.approx(2 * low)


def test_dearer_electricity_raises_only_the_electricity_line(base):
    from simpo_site.costs import Prices, running

    a = {x.name: x.high for x in running(base)}
    b = {x.name: x.high for x in running(base, Prices(electricity_per_mwh=(55.0, 184.0)))}
    assert b["electricity"] == pytest.approx(2 * a["electricity"])
    assert all(b[k] == a[k] for k in a if k != "electricity")


def test_every_flow_has_a_route_and_the_fleet_carries_it(base):
    from simpo_site.logistics import fleet

    f = fleet(base)
    assert {x.what for x in f.flows} >= {"leaves and herbs", "seedlings", "kitchen waste"}
    for x in f.flows:
        assert x.metres > 0 and x.crates_a_day > 0
        assert x.trips(f.carrier) * f.carrier.crates >= x.crates_a_day
    assert f.carriers >= 2 and f.trips > 50


def test_bigger_loads_mean_fewer_trips_and_slower_carriers_more_hours(base):
    from simpo_site.logistics import Carrier, fleet

    usual = fleet(base)
    assert fleet(base, Carrier(crates=4)).trips < usual.trips
    assert fleet(base, Carrier(speed=0.4)).hours > usual.hours


def test_a_trip_is_there_and_back_with_two_stops():
    from simpo_site.logistics import Carrier, Flow

    flow = Flow("x", "rack halls", "kitchen", 10, 8)
    assert flow.trip_s(Carrier(speed=1.0, load_s=30)) == pytest.approx(2 * 45 + 60)
    assert flow.trips(Carrier(crates=3)) == 4
