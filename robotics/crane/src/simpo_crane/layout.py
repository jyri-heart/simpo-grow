"""How much grows on a square metre of hall floor, for different shapes of rack module.

A rack module is two racks facing one crane aisle, with a work cell at one end. The base
case follows hardware/site-concept/dimensions.py. Everything here is geometry: it says how
many plants fit, not what a layout costs or whether its machinery works.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

SITES_PER_M2 = 25.0  # plant sites per square metre of tray: 72 on a 2.4 x 1.2 m tray
CYCLE_DAYS = 35  # lettuce from tray to harvest; an assumption, as in docs/site-concept.md


@dataclass(frozen=True)
class Module:
    name: str
    needs: str = ""  # what this layout asks for beyond the base case
    levels: int = 12
    level_pitch: float = 0.5
    first_level: float = 0.8
    positions: int = 12  # trays along the aisle, per level and side
    tray_l: float = 2.4
    tray_d: float = 1.2
    depth_trays: int = 1  # trays behind one another on each side of the aisle
    position_gap: float = 0.1  # between trays along the aisle, for the rack uprights
    rack_gap: float = 0.1  # rack depth beyond the trays
    aisle_gap: float = 0.3  # aisle width beyond one tray depth
    work_cell_l: float = 4.0
    transfer_lane: float = 0.0  # lane across the aisle ends for a car that moves the crane
    top_gap: float = 0.7  # from the top of the highest level to the ceiling

    @property
    def rack_d(self) -> float:
        return self.depth_trays * self.tray_d + self.rack_gap

    @property
    def aisle_w(self) -> float:
        return self.tray_d + self.aisle_gap

    @property
    def width(self) -> float:
        return 2 * self.rack_d + self.aisle_w

    @property
    def length(self) -> float:
        rack = self.positions * (self.tray_l + self.position_gap)
        return rack + self.work_cell_l + self.transfer_lane

    @property
    def hall_h(self) -> float:
        return self.first_level + self.levels * self.level_pitch + self.top_gap

    @property
    def floor(self) -> float:
        return self.width * self.length

    @property
    def trays(self) -> int:
        return 2 * self.depth_trays * self.levels * self.positions

    @property
    def tray_sites(self) -> int:
        return round(self.tray_l * self.tray_d * SITES_PER_M2)

    @property
    def sites(self) -> int:
        return self.trays * self.tray_sites

    @property
    def canopy(self) -> float:
        return self.trays * self.tray_l * self.tray_d

    @property
    def aisle_share(self) -> float:
        """The part of the module's width that is aisle."""
        return self.aisle_w / self.width

    @property
    def growing_share(self) -> float:
        """The part of the whole floor, work cell included, that has trays above it."""
        return self.canopy / self.levels / self.floor

    @property
    def canopy_per_floor(self) -> float:
        return self.canopy / self.floor

    @property
    def sites_per_floor(self) -> float:
        return self.sites / self.floor

    @property
    def heads_per_floor_day(self) -> float:
        return self.sites_per_floor / CYCLE_DAYS

    @property
    def sites_per_volume(self) -> float:
        return self.sites / (self.floor * self.hall_h)


BASE = Module("Site concept as it is")

# The first front-page picture: free-driving robots between low, shallow racks. The racks
# stop where the Lifter's forks stop, and the aisle is what the Lifter needs to turn.
FLOOR_ROBOTS = Module(
    "Floor robots between the racks",
    needs="Nothing new, but it is the layout we are moving away from",
    levels=5,
    level_pitch=0.48,
    first_level=0.42,
    positions=27,
    tray_l=1.13,
    tray_d=0.52,
    position_gap=0.12,
    aisle_gap=2.58,
    work_cell_l=0.0,
    top_gap=0.8,
)

VARIANTS = (
    FLOOR_ROBOTS,
    BASE,
    replace(
        BASE,
        name="Longer aisle, 24 positions",
        needs="A crane that travels 60 m; one crane serves twice the trays",
        positions=24,
    ),
    replace(
        BASE,
        name="Taller, 16 levels",
        needs="A hall 9.5 m high and a taller crane",
        levels=16,
    ),
    replace(
        BASE,
        name="Taller, 20 levels",
        needs="A hall 11.5 m high; fire and building rules for high racking",
        levels=20,
    ),
    replace(
        BASE,
        name="Two trays deep",
        needs="Forks that reach 2.5 m, and moving the front tray to reach the back one",
        depth_trays=2,
    ),
    replace(
        BASE,
        name="Narrow trays, 0.8 m deep",
        needs="A third more trays to handle for the same crop",
        tray_d=0.8,
    ),
    replace(
        BASE,
        name="Two deep, 16 levels, 24 positions",
        needs="All of the above at once",
        depth_trays=2,
        levels=16,
        positions=24,
    ),
    replace(
        BASE,
        name="With a transfer lane, cranes shared",
        needs="A transfer car; half the cranes for 13 % more hall length",
        transfer_lane=4.4,
    ),
)


def table(variants: tuple[Module, ...] = VARIANTS) -> str:
    base = BASE.sites_per_floor
    lines = [
        f"{'layout':<36}{'aisle':>7}{'hall':>7}{'floor':>8}{'sites':>8}"
        f"{'sites/m2':>10}{'heads/m2/day':>14}{'vs now':>8}"
    ]
    for m in variants:
        lines.append(
            f"{m.name:<36}{m.aisle_w:>5.1f} m{m.hall_h:>5.1f} m{m.floor:>5.0f} m2{m.sites:>8}"
            f"{m.sites_per_floor:>10.0f}{m.heads_per_floor_day:>14.1f}"
            f"{m.sites_per_floor / base:>7.2f}x"
        )
    return "\n".join(lines)
