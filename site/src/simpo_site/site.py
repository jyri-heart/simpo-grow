"""One site for one year: weather, heat, light, harvest, kitchen, orders and delivery.

Hour by hour for heat and lamps, day by day for everything else. Every part is a rule of
thumb. The point is to see which part runs out first and roughly how big the numbers are,
not to predict any of them.
"""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field, replace

from simpo_crane.crane import times
from simpo_crane.layout import BASE, Module

from simpo_site.crops import (
    LAMP_REACHES_CROP,
    LED_MOL_PER_KWH,
    MUSHROOM,
    SUN_MOL_PER_KWH,
    crop,
)
from simpo_site.heat import DataCentre, Glasshouse, HallCooling
from simpo_site.kitchen import Kitchen
from simpo_site.weather import Hour, year

FRUIT_LAG_DAYS = 21  # fruit picked today was made by the light of the last three weeks
RUN_IN_DAYS = 120  # the year starts with the site in full production, stores included


@dataclass(frozen=True)
class Site:
    data_centre: DataCentre = field(default_factory=DataCentre)
    glasshouse: Glasshouse = field(default_factory=Glasshouse)
    cooling: HallCooling = field(default_factory=HallCooling)
    kitchen: Kitchen = field(default_factory=Kitchen)
    # ---- growing
    modules: int = 2
    module: Module = BASE
    rack_plan: tuple[tuple[str, float], ...] = (
        ("lettuce", 0.45),
        ("leafy greens", 0.30),
        ("herbs", 0.05),
        ("potato", 0.20),
    )
    glass_plan: tuple[tuple[str, float], ...] = (
        ("cucumber", 0.45),
        ("tomato", 0.40),
        ("sweet pepper", 0.15),
    )
    mushroom_shelf_m2: float = 300.0  # shelves in a dark room
    glass_crop_share: float = 0.9  # the rest of the glasshouse floor is paths and headers
    glass_lamp_kw_per_m2: float = 0.10  # installed lamp power over the crop
    hall_heat_to_glasshouse: bool = False  # pipe the rack halls' spare heat to the glasshouse
    rack_lamps_from_hour: int = 18  # rack lamps run through the night, when cooling is free
    # ---- work cells: one tray at a time, as in simpo_crane
    stations_per_module: int = 2
    work_minutes: float = 10.0
    work_hours: float = 20.0
    # ---- kitchen and orders
    residents: int = 2500
    meals_per_resident: float = 1.0  # meals ordered per resident per day
    produce_g_per_meal: float = 350.0  # our own produce in one meal
    meal_kcal: float = 700.0
    # ---- delivery
    rovers: int = 80
    trip_m: float = 600.0  # one way, on average
    rover_kmh: float = 5.0
    handover_min: float = 4.0
    loading_min: float = 2.0
    meals_per_trip: float = 2.0  # most stops are households
    delivery_hours: float = 6.0  # the lunch and dinner windows together

    @property
    def canopy_m2(self) -> float:
        return self.modules * self.module.canopy

    @property
    def rack_areas(self) -> list:
        """Each rack crop and its canopy. A crop that takes two levels gets half the area."""
        return [(crop(n), self.canopy_m2 * share / crop(n).levels) for n, share in self.rack_plan]

    @property
    def glass_crop_m2(self) -> float:
        return self.glasshouse.floor_m2 * self.glass_crop_share

    @property
    def trays_handled_per_day(self) -> float:
        """What the work cells and the cranes can do in a day, whichever is slower."""
        cell = self.stations_per_module * self.work_hours * 60 / self.work_minutes
        crane = self.work_hours * 3600 / times(self.module).swap_s
        return self.modules * min(cell, crane)

    @property
    def trays_wanted_per_day(self) -> float:
        tray_m2 = self.module.tray_l * self.module.tray_d
        return sum(area / tray_m2 * c.visits / c.cycle_days for c, area in self.rack_areas)

    @property
    def trip_minutes(self) -> float:
        """Loading, out, handing over and back."""
        drive = 2 * self.trip_m / (self.rover_kmh * 1000 / 60)
        return drive + self.handover_min + self.loading_min

    @property
    def deliveries_per_day(self) -> float:
        trips = self.rovers * self.delivery_hours * 60 / self.trip_minutes
        return trips * self.meals_per_trip


@dataclass
class Day:
    day: int
    month: int
    outside_c: float = 0.0
    sun_kwh_m2: float = 0.0
    glass_heat_kwh: float = 0.0  # heat the glasshouse asked for
    heat_from_halls_kwh: float = 0.0
    heat_from_dc_kwh: float = 0.0
    heat_short_kwh: float = 0.0
    dc_heat_unused_kwh: float = 0.0
    hall_heat_dumped_kwh: float = 0.0
    kwh: Counter = field(default_factory=Counter)  # electricity, by use
    harvest_kg: Counter = field(default_factory=Counter)  # by crop
    wanted: float = 0.0  # meals ordered
    served: float = 0.0
    limit: str = ""  # what kept meals from being served, if anything
    spoiled_kg: float = 0.0
    own_kcal: float = 0.0  # energy from our own produce in the meals served
    own_protein_g: float = 0.0


@dataclass
class Result:
    site: Site
    days: list[Day]

    def total(self, pick) -> float:
        return sum(pick(d) for d in self.days)

    @property
    def meals(self) -> float:
        return self.total(lambda d: d.served)

    @property
    def served_share(self) -> float:
        return self.meals / self.total(lambda d: d.wanted)

    @property
    def harvest_kg(self) -> Counter:
        out: Counter = Counter()
        for d in self.days:
            out.update(d.harvest_kg)
        return out

    @property
    def kwh(self) -> Counter:
        out: Counter = Counter()
        for d in self.days:
            out.update(d.kwh)
        return out

    @property
    def own_kcal_share(self) -> float:
        """The part of the meals' energy that grew on the site. The rest is bought in."""
        return self.total(lambda d: d.own_kcal) / (self.meals * self.site.meal_kcal)

    @property
    def limits(self) -> Counter:
        return Counter(d.limit for d in self.days if d.limit)

    @property
    def dc_heat_used_share(self) -> float:
        offered = 8760 * self.site.data_centre.captured_kw
        used = self.total(lambda d: d.heat_from_dc_kwh)
        if self.site.data_centre.heat_pump:  # part of what was delivered is the pump's own work
            used *= (self.site.data_centre.cop - 1) / self.site.data_centre.cop
        return used / offered


def simulate(
    site: Site | None = None, hours: list[Hour] | None = None, cold_start: bool = False
) -> Result:
    """Run the site through the year. With `cold_start` it begins empty on 1 January."""
    site = site or Site()
    hours = hours or year()
    g, dc = site.glasshouse, site.data_centre
    racks = site.rack_areas
    glass = [(crop(name), site.glass_crop_m2 * share) for name, share in site.glass_plan]
    handling = min(1.0, site.trays_handled_per_day / max(site.trays_wanted_per_day, 1e-9))
    lamp_mol_per_h = site.glass_lamp_kw_per_m2 * LED_MOL_PER_KWH * LAMP_REACHES_CROP
    glass_light_goal = max((c.light for c, _ in glass), default=0.0)
    glass_lit_hours = max((c.lit_hours for c, _ in glass), default=0.0)
    recent_light: deque[float] = deque(maxlen=FRUIT_LAG_DAYS)
    stock: deque[list] = deque()  # [last good count, kg, kcal per kg, protein g per kg]
    count = 0  # days simulated so far, run-in included
    days: list[Day] = []

    # Run the end of the year first, so that January starts with plants in every tray, fruit
    # on the vines and food in the stores. Those days are not reported.
    run_in = 0 if cold_start else RUN_IN_DAYS * 24
    for start in range(-run_in, len(hours), 24):
        today = hours[start : start + 24] if start >= 0 else hours[start:][:24]
        age = start // 24 + (0 if cold_start else 10_000)  # days the site has been running
        d = Day(day=today[0].day, month=today[0].month)
        d.outside_c = sum(h.temp_c for h in today) / 24
        d.sun_kwh_m2 = sum(h.sun_w for h in today) / 1000
        light_today, asked, got = 0.0, 0.0, 0.0
        for h in today:
            # rack halls: lamps on for each crop's hours, starting in the evening
            since = (h.hour - site.rack_lamps_from_hour) % 24
            hall_kw = sum(c.lamp_kw_per_m2 * area for c, area in racks if since < c.lit_hours)
            d.kwh["rack lamps"] += hall_kw
            # glasshouse: sunlight first, lamps when it is dim and the day's light is short
            sun_mol = h.sun_w / 1000 * SUN_MOL_PER_KWH * g.transmission
            lamps_on = (
                2 <= h.hour < 2 + glass_lit_hours
                and sun_mol < 0.5 * lamp_mol_per_h * 3
                and light_today < glass_light_goal
            )
            lamp_kw = site.glass_lamp_kw_per_m2 * site.glass_crop_m2 if lamps_on else 0.0
            light_today += sun_mol + (lamp_mol_per_h if lamps_on else 0.0)
            d.kwh["glasshouse lamps"] += lamp_kw
            # heat: the glasshouse takes the halls' spare heat first if it is piped there
            need = g.demand_kw(h.temp_c, h.sun_w, lamp_kw)
            from_halls = min(need, hall_kw) if site.hall_heat_to_glasshouse else 0.0
            from_dc = min(need - from_halls, dc.deliverable_kw)
            dumped = hall_kw - from_halls
            d.glass_heat_kwh += need
            d.heat_from_halls_kwh += from_halls
            d.heat_from_dc_kwh += from_dc
            d.heat_short_kwh += need - from_halls - from_dc
            d.dc_heat_unused_kwh += dc.deliverable_kw - from_dc
            d.hall_heat_dumped_kwh += dumped
            d.kwh["heat pump"] += dc.electricity_for(from_dc)
            d.kwh["hall cooling"] += site.cooling.electricity_kw(dumped, h.temp_c)
            asked += need
            got += from_halls + from_dc
        warm_enough = got / asked if asked else 1.0
        recent_light.append(light_today * warm_enough)
        fruit_light = sum(recent_light) / len(recent_light)

        # ---- harvest
        for c, area in racks:
            if age >= c.cycle_days:
                d.harvest_kg[c.name] = area * c.light * c.g_per_mol / 1000 * handling
        for c, area in glass:
            if age >= c.cycle_days:
                d.harvest_kg[c.name] = area * min(fruit_light, c.light) * c.g_per_mol / 1000
        for name, kg in d.harvest_kg.items():
            c = crop(name)
            stock.append([count + c.keeps_days, kg, c.kcal_per_kg, c.protein_g_per_kg])
        m = MUSHROOM
        if site.mushroom_shelf_m2 and age >= m.cycle_days:
            kg = site.mushroom_shelf_m2 * m.kg_per_shelf_m2_year / 365
            d.harvest_kg[m.name] = kg
            d.kwh["mushroom rooms"] = kg * m.kwh_per_kg
            stock.append([count + m.keeps_days, kg, m.kcal_per_kg, m.protein_g_per_kg])

        # ---- kitchen, orders and delivery
        weekend = d.day % 7 >= 5
        d.wanted = site.residents * site.meals_per_resident * (0.9 if weekend else 1.04)
        per_meal = site.produce_g_per_meal / 1000
        in_stock = sum(batch[1] for batch in stock)
        caps = {
            "": d.wanted,
            "produce": in_stock / per_meal,
            "kitchen": site.kitchen.meals_per_day(site.produce_g_per_meal),
            "delivery": site.deliveries_per_day,
        }
        d.limit = min(caps, key=caps.get)
        d.served = caps[d.limit]
        use = d.served * per_meal
        for batch in sorted(stock, key=lambda b: b[0]):  # oldest first
            take = min(use, batch[1])
            batch[1] -= take
            use -= take
            d.own_kcal += take * batch[2]
            d.own_protein_g += take * batch[3]
        d.spoiled_kg = sum(b[1] for b in stock if b[0] <= count)
        stock = deque(b for b in stock if b[0] > count and b[1] > 1e-9)
        count += 1
        d.kwh["kitchen"] = d.served * site.kitchen.kwh_per_meal
        if start >= 0:
            days.append(d)
    return Result(site, days)


def residents_fed(site: Site | None = None, served: float = 0.97) -> int:
    """The most residents the harvest feeds that well, to the nearest fifty.

    The kitchen and the delivery robots are taken to be big enough: this asks what the
    growing space can carry. `rovers_needed` then says what delivering it would take.
    """
    site = site or Site()
    site = replace(site, kitchen=replace(site.kitchen, lines=10**6), rovers=10**9)
    hours = year()
    low, high = 0, 200_000
    while high - low > 50:
        middle = (low + high) // 2
        if simulate(replace(site, residents=middle), hours).served_share >= served:
            low = middle
        else:
            high = middle
    return low


def rovers_needed(site: Site, meals_per_day: float) -> int:
    """Delivery robots that carry this many meals in the delivery hours."""
    one = replace(site, rovers=1).deliveries_per_day
    return int(-(-meals_per_day // one))


def glasshouse_for_all_heat(site: Site, outside_c: float = -25.0) -> float:
    """Glasshouse floor, in m2, that would use all the data centre's heat on a cold night."""
    per_m2 = replace(site.glasshouse, floor_m2=1.0).demand_kw(outside_c, 0.0, 0.0)
    return site.data_centre.deliverable_kw / per_m2
