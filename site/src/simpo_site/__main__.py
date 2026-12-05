"""Run one site for a year: `uv run simpo-site-sim`.

With `--crops` it prints the crop table instead.
"""

from __future__ import annotations

import sys
from dataclasses import replace

from simpo_site.costs import costs
from simpo_site.crops import CROPS
from simpo_site.logistics import Carrier, fleet
from simpo_site.site import (
    Result,
    Site,
    glasshouse_for_all_heat,
    residents_fed,
    rovers_needed,
    simulate,
)

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def print_crops() -> None:
    print(
        f"{'crop':<14}{'space':<12}{'light':>6}{'cycle':>7}{'kg/m2/yr':>10}"
        f"{'kWh/kg':>8}{'kWh/1000 kcal':>15}"
    )
    for c in CROPS.values():
        print(
            f"{c.name:<14}{c.space:<12}{c.light:>6.0f}{c.cycle_days:>5} d"
            f"{c.yearly_kg_per_m2:>10.0f}{c.lamp_kwh_per_kg:>8.1f}{c.lamp_kwh_per_1000_kcal:>15.0f}"
        )


def print_year(r: Result) -> None:
    s = r.site
    print(
        f"site: {s.modules} rack modules ({s.canopy_m2:.0f} m2 of crop), "
        f"glasshouse {s.glasshouse.floor_m2:.0f} m2, "
        f"data centre {s.data_centre.it_kw / 1000:.0f} MW, "
        f"{s.residents} residents"
    )
    print(
        f"{'':<5}{'outside':>8}{'sun':>7}{'heat need':>11}{'short':>7}{'lamps':>8}"
        f"{'harvest':>9}{'meals/day':>11}{'served':>8}  limit"
    )
    for month in range(12):
        days = [d for d in r.days if d.month == month]
        n = len(days)
        wanted = sum(d.wanted for d in days)
        limits = [d.limit for d in days if d.limit]
        limit = max(set(limits), key=limits.count) if limits else ""
        lamps = sum(d.kwh["rack lamps"] + d.kwh["glasshouse lamps"] for d in days)
        print(
            f"{MONTHS[month]:<5}{sum(d.outside_c for d in days) / n:>6.0f} C"
            f"{sum(d.sun_kwh_m2 for d in days):>7.0f}"
            f"{sum(d.glass_heat_kwh for d in days) / 1000:>7.0f} MWh"
            f"{sum(d.heat_short_kwh for d in days) / 1000:>7.0f}"
            f"{lamps / 1000:>8.0f}"
            f"{sum(sum(d.harvest_kg.values()) for d in days) / 1000:>7.0f} t"
            f"{sum(d.served for d in days) / n:>11.0f}"
            f"{100 * sum(d.served for d in days) / wanted:>7.0f}%  {limit}"
        )
    print()
    harvest, kwh = r.harvest_kg, r.kwh
    total_kwh = sum(kwh.values())
    print(f"meals served: {r.meals:,.0f} of {r.total(lambda d: d.wanted):,.0f} ordered")
    print(f"energy in the meals from our own produce: {100 * r.own_kcal_share:.0f} %")
    print(
        "harvest, tonnes: "
        + ", ".join(f"{name} {kg / 1000:.0f}" for name, kg in harvest.most_common())
    )
    print(f"spoiled before it was used: {r.total(lambda d: d.spoiled_kg) / 1000:.0f} t")
    print(
        f"electricity: {total_kwh / 1e6:.2f} GWh ("
        + ", ".join(f"{name} {v / 1e6:.2f}" for name, v in kwh.most_common())
        + f"), {total_kwh / r.meals:.1f} kWh per meal"
    )
    need = r.total(lambda d: d.glass_heat_kwh)
    print(
        f"glasshouse heat: {need / 1e6:.2f} GWh needed, "
        f"{r.total(lambda d: d.heat_short_kwh) / 1e6:.2f} GWh short; "
        f"the data centre's heat is {100 * r.dc_heat_used_share:.0f} % used"
    )
    print(f"rack hall heat thrown away: {r.total(lambda d: d.hall_heat_dumped_kwh) / 1e6:.2f} GWh")
    print(
        f"work cells: {s.trays_wanted_per_day:.0f} trays a day wanted, "
        f"{s.trays_handled_per_day:.0f} possible; "
        f"delivery: {s.deliveries_per_day:.0f} meals a day possible"
    )
    limits = r.limits
    if limits:
        print("days held back by: " + ", ".join(f"{k} {v}" for k, v in limits.most_common()))


def print_costs(r: Result) -> None:
    c = costs(r)

    def row(x, low, high):
        print(f"  {x.name:<40}{low / 1e6:>7.2f}{high / 1e6:>8.2f}{'   guess' if x.guess else ''}")

    print(f"{'million euros':<42}{'low':>7}{'high':>8}")
    print("to build")
    for x in c.building:
        row(x, x.low, x.high)
    print(f"  {'total':<40}{c.build[0] / 1e6:>7.2f}{c.build[1] / 1e6:>8.2f}")
    print("a year")
    for x in [*c.running, c.upkeep]:
        row(x, x.low, x.high)
    print(f"  {'total to run':<40}{c.run[0] / 1e6:>7.2f}{c.run[1] / 1e6:>8.2f}")
    print(
        f"  {'payments on the building':<40}{c.payments[0] / 1e6:>7.2f}{c.payments[1] / 1e6:>8.2f}"
    )
    print(f"meals a year: {c.meals:,.0f}")
    low, high = c.per_meal_running_only
    print(f"euros per meal, running only: {low:.2f} to {high:.2f}")
    low, high = c.per_meal
    print(f"euros per meal, with the building paid off over its life: {low:.2f} to {high:.2f}")
    v = c.with_vat()
    print("with VAT, if it cannot be deducted because the food is given away:")
    print(f"  to build: {v.build[0] / 1e6:.1f} to {v.build[1] / 1e6:.1f} million euros")
    print(f"  to run a year: {v.run[0] / 1e6:.2f} to {v.run[1] / 1e6:.2f} million euros")
    low, high = v.per_meal_running_only
    print(f"  euros per meal, running only: {low:.2f} to {high:.2f}")
    low, high = v.per_meal
    print(f"  euros per meal, with the building paid off: {low:.2f} to {high:.2f}")


def print_logistics(r: Result) -> None:
    f = fleet(r)
    c = f.carrier
    print(
        f"carriers on the service corridor: {c.speed} m/s, {c.crates} crates a trip, "
        f"{c.load_s:.0f} s to load or unload (assumptions; busiest day of the year)"
    )
    print(
        f"{'what':<26}{'from':<16}{'to':<12}{'way':>6}{'crates':>8}{'trips':>7}"
        f"{'trip':>8}{'hours':>7}{'carriers':>10}"
    )
    for x in f.flows:
        print(
            f"{x.what:<26}{x.start:<16}{x.end:<12}{x.metres:>4.0f} m{x.crates_a_day:>8.0f}"
            f"{x.trips(c):>7}{x.trip_s(c) / 60:>5.1f} min{x.hours(c):>6.1f}{x.carriers(c):>10.2f}"
        )
    print(
        f"together: {f.trips} trips, {f.km:.0f} km and {f.hours:.1f} carrier-hours a day; "
        f"{f.carriers} carriers with one in reserve"
    )
    print(f"a carrier passes on the corridor every {f.busiest_minutes_between_trips:.0f} minutes")
    for name, other in (
        ("with four crates a trip", Carrier(crates=4)),
        ("at half the speed", Carrier(speed=0.4)),
    ):
        g = fleet(r, other)
        print(f"  {name}: {g.trips} trips, {g.hours:.1f} carrier-hours, {g.carriers} carriers")


def main() -> None:
    if "--logistics" in sys.argv:
        print_logistics(simulate(Site()))
        return
    if "--crops" in sys.argv:
        print_crops()
        return
    if "--costs" in sys.argv:
        print_costs(simulate(Site()))
        return
    site = Site()
    print_year(simulate(site))
    print()
    fed = residents_fed(site)
    print(f"the harvest carries one meal a day for about {fed} residents")
    print(
        f"  delivering them takes {rovers_needed(site, fed * 1.04)} robots, "
        f"each making {site.trip_minutes:.0f}-minute trips"
    )
    print(
        "a glasshouse that used all the data centre's heat on a -25 C night would cover "
        f"{glasshouse_for_all_heat(site):,.0f} m2; this one is {site.glasshouse.floor_m2:,.0f} m2"
    )
    piped = replace(site, hall_heat_to_glasshouse=True)
    r = simulate(piped)
    print(
        "with the rack halls' spare heat piped to the glasshouse: "
        f"{r.total(lambda d: d.heat_from_halls_kwh) / 1e6:.2f} GWh comes from the halls, "
        f"{r.total(lambda d: d.heat_from_dc_kwh) / 1e6:.2f} GWh from the data centre"
    )


if __name__ == "__main__":
    main()
