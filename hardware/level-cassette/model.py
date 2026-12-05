"""Build the 3D model of the level cassette.

    uv run --group cad python hardware/level-cassette/model.py

Writes `models/level-cassette.glb` and `.step`: one cassette seated on four stubs of rack
upright, with a tray above it. Sizes are in millimetres. The frame's tubes are the ones
sized in robotics/crane/src/simpo_crane/cassette.py; everything else is a first sketch.
See docs/self-assembly.md.
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "models"

TRAY_L, TRAY_D, TRAY_H = 2400, 1200, 70
GAP = 100  # between trays along the aisle: room for the uprights
POST = 60  # square upright
BEAM_H, BEAM_B, WALL = 60, 40, 2  # long beams, standing on the narrow side
CROSS = 30  # square cross members
CROSS_X = (300, 1200, 2100)
FORK_X = (700, 1700)  # centre lines of the crane's two forks
FORK_W, FORK_T = 120, 45
RUNNER_H = 50  # the tray's feet: the forks pass between them, above the front beam
LAMP_X = (120, 480, 900, 1020, 1380, 1500, 1920, 2280)  # clear of forks and cross members
LAMP_W, LAMP_T = 60, 28
GUTTER_W, GUTTER_H = 90, 50

COLOURS = {
    "frame": (0.62, 0.66, 0.71, 1),
    "hooks": (0.16, 0.20, 0.27, 1),
    "lamps": (0.95, 0.72, 0.16, 1),
    "water": (0.25, 0.52, 0.84, 1),
    "power": (0.91, 0.35, 0.05, 1),
    "uprights": (0.82, 0.84, 0.87, 1),
    "tray": (0.95, 0.95, 0.93, 1),
    "forks": (0.91, 0.35, 0.05, 0.45),
}


def box(x, y, z, w, d, h):
    return cq.Solid.makeBox(w, d, h, cq.Vector(x, y, z))


def tube(x, y, z, length, b, h, along="x"):
    """A hollow rectangular tube starting at (x, y, z), running along X or Y."""
    if along == "x":
        outer = box(x, y, z, length, b, h)
        inner = box(x - 1, y + WALL, z + WALL, length + 2, b - 2 * WALL, h - 2 * WALL)
    else:
        outer = box(x, y, z, b, length, h)
        inner = box(x + WALL, y - 1, z + WALL, b - 2 * WALL, length + 2, h - 2 * WALL)
    return outer.cut(inner)


def cassette():
    x0, x1 = -GAP / 2 + POST / 2, TRAY_L + GAP / 2 - POST / 2  # beams run upright to upright
    front, back = 0, TRAY_D - BEAM_B
    frame = [tube(x0, y, 0, x1 - x0, BEAM_B, BEAM_H) for y in (front, back)]
    frame += [
        tube(x - CROSS / 2, BEAM_B, 0, back - BEAM_B, CROSS, CROSS, along="y") for x in CROSS_X
    ]
    hooks = []
    for y in (front, back):
        for x, into in ((x0, -1), (x1, 1)):
            plate = box(x - (6 if into < 0 else 0), y - 10, -10, 6, BEAM_B + 20, BEAM_H + 20)
            tab = box(x + (-18 if into < 0 else 6), y + 8, 30, 12, BEAM_B - 16, 40)
            tip = box(x + (-30 if into < 0 else 18), y + 8, 5, 12, BEAM_B - 16, 65)
            hooks += [plate, tab, tip]
    lamps = [
        box(x - LAMP_W / 2, BEAM_B + 30, 4, LAMP_W, back - BEAM_B - GUTTER_W - 70, LAMP_T)
        for x in LAMP_X
    ]
    gy = back - GUTTER_W - 15
    gutter = box(60, gy, 4, TRAY_L - 120, GUTTER_W, GUTTER_H).cut(
        box(59, gy + 3, 7, TRAY_L - 118, GUTTER_W - 6, GUTTER_H)
    )
    water = [
        gutter,
        box(TRAY_L - 30, gy + 20, 10, 60, 50, 36),  # coupling block at the upright
        cq.Solid.makeCylinder(9, 50, cq.Vector(TRAY_L + 30, gy + 45, 28), cq.Vector(1, 0, 0)),
    ]
    power = [box(TRAY_L - 30, BEAM_B + 20, 10, 60, 70, 36)]
    return {
        "frame": (frame, "frame"),
        "hooks": (hooks, "hooks"),
        "lamps": (lamps, "lamps"),
        "water": (water, "water"),
        "power": (power, "power"),
    }


def surroundings():
    posts = [
        box(x - POST / 2, y, -260, POST, POST, 620)
        for x in (-GAP / 2, TRAY_L + GAP / 2)
        for y in (-10, TRAY_D - POST + 10)
    ]
    top = BEAM_H + RUNNER_H
    tray = [box(0, 0, top, TRAY_L, TRAY_D, TRAY_H).cut(box(15, 15, top + 12, 2370, 1170, 70))]
    tray += [box(x - 40, 0, BEAM_H, 80, TRAY_D, RUNNER_H) for x in (60, 1200, 2340)]
    forks = [box(x - FORK_W / 2, -500, BEAM_H + 3, FORK_W, 1650, FORK_T) for x in FORK_X]
    return {
        "uprights": (posts, "uprights"),
        "tray": (tray, "tray"),
        "forks": (forks, "forks"),
    }


def assemble(name, parts):
    assembly = cq.Assembly(name=name)
    for part, (solids, colour) in parts.items():
        shape = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))
        assembly.add(shape, name=part, color=cq.Color(*COLOURS[colour]))
    return assembly


def main():
    OUT.mkdir(exist_ok=True)
    models = {
        "level-cassette": cassette(),
        "level-cassette-in-rack": {**cassette(), **surroundings()},
    }
    for name, parts in models.items():
        assembly = assemble(name, parts)
        assembly.export(str(OUT / f"{name}.glb"), tolerance=1, angularTolerance=0.3)
        assembly.export(str(OUT / f"{name}.step"))
        size = assembly.toCompound().BoundingBox()
        print(f"{name}: {size.xlen:.0f} x {size.ylen:.0f} x {size.zlen:.0f} mm")
    stack = BEAM_H + RUNNER_H + TRAY_H
    print(f"frame {BEAM_H} + tray feet {RUNNER_H} + tray {TRAY_H} = {stack} mm of every level")
    print(f"room for the crop at a 500 mm pitch: {500 - stack} mm")


if __name__ == "__main__":
    main()
