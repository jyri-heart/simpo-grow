"""How much the Carrier can carry and for how long: `uv run simpo-carrier-sim --sizing`.

First estimates from weights, friction and the shape of the base. Nothing is measured. The
motor, battery and caster figures are typical for the hoverboard parts in the parts list and
must be checked against what is actually bought. The frame and the printed axle clamps are
not checked for strength at all.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

G = 9.81


@dataclass(frozen=True)
class Base:
    # ---- weights, kg (estimates)
    frame_kg: float = 6.0  # aluminium profile, plates, fasteners
    motors_kg: float = 5.6  # two hub motors with tyres
    battery_kg: float = 1.2
    rest_kg: float = 4.0  # casters, electronics, wiring, panels, tool plate
    # ---- shape, m (from the detailed design)
    length: float = 0.6
    track: float = 0.5  # between the drive wheels
    axle_from_rear: float = 0.2  # drive wheels sit at the rear third
    caster_from_rear: float = 0.55
    deck_h: float = 0.27
    own_cg_h: float = 0.15
    wheel_r: float = 0.0825
    caster_r: float = 0.0375
    # ---- drive and power (typical figures for the parts, to be measured)
    motor_nm: float = 4.0  # torque one hub motor gives all day without overheating
    motor_peak_nm: float = 12.0  # for a few seconds
    drive_efficiency: float = 0.7  # battery to wheel at low speed
    battery_wh: float = 158.0  # a hoverboard pack: 36 V, 4.4 Ah
    usable: float = 0.8  # of the battery, to make it last
    electronics_w: float = 12.0  # computer, safety controller, sensors
    caster_rated_kg: float = 40.0  # each
    wheel_rated_kg: float = 50.0  # each: a hoverboard carries a person on two
    # ---- floor and driving
    rolling: float = 0.03  # rolling resistance of small solid tyres and casters on concrete
    grip: float = 0.6  # tyre on a dry sealed floor
    speed: float = 0.8
    accel: float = 0.5
    stop_decel: float = 2.0  # an emergency stop

    @property
    def kg(self) -> float:
        return self.frame_kg + self.motors_kg + self.battery_kg + self.rest_kg


@dataclass(frozen=True)
class Load:
    name: str
    kg: float
    height: float  # of the load above the deck, m
    from_rear: float = 0.3  # where its weight sits along the deck; 0.3 is the middle


CRATE_H, CRATE_KG = 0.22, 2.0  # a 600 x 400 mm crate
LOADS = (
    Load("empty", 0.0, 0.0),
    Load("two crates of leaves", 2 * (5 + CRATE_KG), 2 * CRATE_H),
    Load("two crates of fruit", 2 * (14 + CRATE_KG), 2 * CRATE_H),
    Load("three crates of fruit", 3 * (14 + CRATE_KG), 3 * CRATE_H),
    Load("four crates of fruit", 4 * (14 + CRATE_KG), 4 * CRATE_H),
)


@dataclass(frozen=True)
class Sizing:
    load: Load
    kg: float  # robot and load
    on_casters_kg: float  # each caster
    on_wheels_kg: float  # each drive wheel
    cruise_w: float  # from the battery at full speed on the level
    hours: float  # of driving on one charge
    km: float
    accel_nm: float  # torque per motor to speed up
    ramp_nm: float  # torque per motor to hold speed up the ramp
    sill_mm: float  # the highest edge the casters climb with the motors' peak torque
    tips_forward_at: float  # braking, m/s2, at which the rear wheels lift
    tips_back_at: float  # speeding up, m/s2, at which the casters lift
    tips_sideways_at: float  # m/s2 across

    def problems(self, base: Base) -> list[str]:
        out = []
        if self.on_casters_kg > base.caster_rated_kg:
            out.append("casters overloaded")
        if self.on_wheels_kg > base.wheel_rated_kg:
            out.append("drive wheels overloaded")
        if max(self.accel_nm, self.ramp_nm) > base.motor_nm:
            out.append("motors too weak to do this all day")
        if self.tips_forward_at < 2 * base.stop_decel:
            out.append("could tip forward in an emergency stop")
        if self.tips_back_at < 2 * base.accel:
            out.append("could tip back when starting")
        if self.sill_mm < 5:
            out.append("stops at a 5 mm edge")
        return out


def sill_force(caster_load_n: float, r: float, h: float) -> float:
    """Push needed to roll a wheel of radius r, carrying this load, slowly up an edge h."""
    if h >= r:
        return math.inf
    return caster_load_n * math.sqrt(2 * r * h - h * h) / (r - h)


def size(load: Load, base: Base | None = None, ramp: float = 0.05) -> Sizing:
    b = base or Base()
    kg = b.kg + load.kg
    # where the weight sits: along the base from the rear, and above the floor
    own_x = b.length / 2
    x = (b.kg * own_x + load.kg * load.from_rear) / kg
    h = (b.kg * b.own_cg_h + load.kg * (b.deck_h + load.height / 2)) / kg
    wheelbase = b.caster_from_rear - b.axle_from_rear
    front_share = (x - b.axle_from_rear) / wheelbase
    on_casters = kg * front_share / 2
    on_wheels = kg * (1 - front_share) / 2

    roll_n = b.rolling * kg * G
    cruise_w = roll_n * b.speed / b.drive_efficiency + b.electronics_w
    hours = b.battery_wh * b.usable / cruise_w
    accel_nm = (kg * b.accel + roll_n) * b.wheel_r / 2
    ramp_nm = (kg * G * ramp + roll_n) * b.wheel_r / 2

    # the push the two motors can give for a moment, if the tyres grip
    push = min(2 * b.motor_peak_nm / b.wheel_r, b.grip * 2 * on_wheels * G)
    sill = 0.0
    for tenth_mm in range(1, int(b.caster_r * 10000)):
        if sill_force(2 * on_casters * G, b.caster_r, tenth_mm / 10000) > push:
            break
        sill = tenth_mm / 10
    return Sizing(
        load=load,
        kg=kg,
        on_casters_kg=on_casters,
        on_wheels_kg=on_wheels,
        cruise_w=cruise_w,
        hours=hours,
        km=hours * b.speed * 3.6,
        accel_nm=accel_nm,
        ramp_nm=ramp_nm,
        sill_mm=sill,
        tips_forward_at=G * (b.caster_from_rear - x) / h,
        tips_back_at=G * (x - b.axle_from_rear) / h,
        tips_sideways_at=G * (b.track / 2) / h,
    )


def table(base: Base | None = None) -> str:
    b = base or Base()
    lines = [
        f"{'load':<24}{'total':>7}{'caster':>8}{'wheel':>7}{'cruise':>8}{'drives':>8}"
        f"{'start':>8}{'5% ramp':>9}{'edge':>7}{'tips at':>9}  verdict"
    ]
    for load in LOADS:
        s = size(load, b)
        verdict = "; ".join(s.problems(b)) or "ok"
        lines.append(
            f"{load.name:<24}{s.kg:>4.0f} kg{s.on_casters_kg:>5.0f} kg{s.on_wheels_kg:>4.0f} kg"
            f"{s.cruise_w:>6.0f} W{s.hours:>6.1f} h{s.accel_nm:>5.1f} Nm{s.ramp_nm:>6.1f} Nm"
            f"{s.sill_mm:>4.0f} mm{s.tips_forward_at:>5.1f} m/s2  {verdict}"
        )
    return "\n".join(lines)
