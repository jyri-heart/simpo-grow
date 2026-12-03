"""Is the level cassette's frame stiff and strong enough? Beam formulas, nothing more.

The cassette hangs on four hooks, one on each upright at its corners. Two long beams run
along the aisle between the hooks, one at the front and one at the back, and the tray
stands on them. Each beam is checked as a simply supported beam under an even load: half
the tray and half the cassette. Section values are for sharp-cornered tubes, a few per cent
above the tables for real rounded ones. This is a first sizing, not a structural design:
joints, hooks, buckling, vibration and fatigue are not checked.
"""

from __future__ import annotations

from dataclasses import dataclass

from simpo_crane.layout import BASE, Module

G = 9.81


@dataclass(frozen=True)
class Material:
    name: str
    e_mpa: float  # stiffness
    yield_mpa: float
    kg_m3: float


STEEL = Material("steel S235", 210_000, 235, 7850)
ALUMINIUM = Material("aluminium 6060-T66", 70_000, 160, 2700)


@dataclass(frozen=True)
class Tube:
    """A rectangular hollow section, standing on its narrow side. Sizes in millimetres."""

    h: float
    b: float
    t: float
    material: Material = STEEL

    @property
    def name(self) -> str:
        return f"{self.h:.0f}x{self.b:.0f}x{self.t:g} {self.material.name}"

    @property
    def area(self) -> float:
        return self.h * self.b - (self.h - 2 * self.t) * (self.b - 2 * self.t)

    @property
    def inertia(self) -> float:
        """Second moment of area about the horizontal axis, mm4."""
        inner = (self.b - 2 * self.t) * (self.h - 2 * self.t) ** 3
        return (self.b * self.h**3 - inner) / 12

    @property
    def kg_per_m(self) -> float:
        return self.area * self.material.kg_m3 / 1e6


@dataclass(frozen=True)
class Frame:
    beam: Tube = Tube(60, 40, 2)
    cross: Tube = Tube(30, 30, 2)
    cross_members: int = 3
    hooks_kg: float = 1.6  # four plate hooks
    lamp_kg_per_m2: float = 2.5  # LED bars and their driver, per square metre lit
    gutter_kg: float = 4.0  # drain gutter, feed pipe, valve
    plugs_kg: float = 1.5  # one water coupling pair and one power and data plug

    def frame_kg(self, module: Module = BASE) -> float:
        beams = 2 * module.tray_l * self.beam.kg_per_m
        cross = self.cross_members * module.tray_d * self.cross.kg_per_m
        return beams + cross + self.hooks_kg

    def mass(self, module: Module = BASE) -> float:
        lamps = self.lamp_kg_per_m2 * module.tray_l * module.tray_d
        return self.frame_kg(module) + lamps + self.gutter_kg + self.plugs_kg


@dataclass(frozen=True)
class Check:
    beam: Tube
    cassette_kg: float
    load_n_per_m: float  # on one beam
    sag_mm: float  # in the middle, tray standing still
    span_over_sag: float
    stress_mpa: float  # with the load factor
    safety: float  # yield over stress
    end_slope_mm_per_m: float

    def ok(self, span_over_sag: float = 500, safety: float = 3.0) -> bool:
        return self.span_over_sag >= span_over_sag and self.safety >= safety


TRAY_FULL_KG = 90.0  # a planted tray with water: our assumption, to be weighed
SET_DOWN_FACTOR = 1.5  # the crane sets a tray down with a bump


def check(
    frame: Frame | None = None, module: Module = BASE, tray_kg: float = TRAY_FULL_KG
) -> Check:
    frame = frame or Frame()
    beam = frame.beam
    span = (module.tray_l + module.position_gap) * 1000  # hook to hook, mm
    cassette = frame.mass(module)
    w = (tray_kg + cassette) / 2 * G / (module.tray_l * 1000)  # N per mm of beam
    ei = beam.material.e_mpa * beam.inertia
    # the load covers the tray's length, a little less than the span: treat it as the span
    sag = 5 * w * span**4 / (384 * ei)
    moment = SET_DOWN_FACTOR * w * span**2 / 8
    stress = moment * (beam.h / 2) / beam.inertia
    slope = w * span**3 / (24 * ei)  # radians at the hooks
    return Check(
        beam=beam,
        cassette_kg=cassette,
        load_n_per_m=w * 1000,
        sag_mm=sag,
        span_over_sag=span / sag,
        stress_mpa=stress,
        safety=beam.material.yield_mpa / stress,
        end_slope_mm_per_m=slope * 1000,
    )


CANDIDATES = (
    Tube(40, 40, 2),
    Tube(50, 30, 2),
    Tube(60, 40, 2),
    Tube(80, 40, 2),
    Tube(60, 40, 3, ALUMINIUM),
    Tube(80, 40, 3, ALUMINIUM),
    Tube(100, 40, 3, ALUMINIUM),
)


def table(module: Module = BASE) -> str:
    lines = [
        f"{'long beams':<34}{'cassette':>9}{'sag':>8}{'span/sag':>10}{'stress':>9}"
        f"{'safety':>8}  verdict"
    ]
    for tube in CANDIDATES:
        c = check(Frame(beam=tube), module)
        verdict = "ok" if c.ok() else "too soft" if c.safety >= 3 else "too weak"
        lines.append(
            f"{tube.name:<34}{c.cassette_kg:>6.0f} kg{c.sag_mm:>5.1f} mm{c.span_over_sag:>10.0f}"
            f"{c.stress_mpa:>5.0f} MPa{c.safety:>8.1f}  {verdict}"
        )
    return "\n".join(lines)
