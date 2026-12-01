"""Build the 3D models of the site concept.

    uv run --group cad python hardware/site-concept/model.py

Writes two models to the `models/` directory next to this file, each as GLB (coloured, for
web and 3D viewers) and STEP (for CAD programs):

- `rack-module`: one rack module in detail, with its crane and work cell
- `site`: the whole example site as simple building volumes

Dimensions come from dimensions.py, in metres; the models are in millimetres. Everything is
a planning sketch in three dimensions: shapes are simplified and nothing is engineered.
"""

from pathlib import Path

import cadquery as cq

import dimensions as d

OUT = Path(__file__).parent / "models"
MM = 1000  # millimetres per metre

COLOURS = {
    "floor": (0.80, 0.80, 0.78, 1),
    "steel": (0.62, 0.66, 0.71, 1),
    "trays": (0.95, 0.95, 0.93, 1),
    "crop": (0.25, 0.57, 0.26, 1),
    "lights": (0.95, 0.72, 0.16, 1),
    "water": (0.25, 0.52, 0.84, 1),
    "tanks": (0.22, 0.25, 0.30, 1),
    "crane": (0.91, 0.35, 0.05, 1),
    "robot": (0.16, 0.20, 0.27, 1),
    "person": (0.36, 0.39, 0.45, 1),
    "data_centre": (0.16, 0.20, 0.27, 1),
    "service": (0.93, 0.89, 0.80, 1),
    "hall": (0.80, 0.85, 0.94, 0.28),
    "glass": (0.72, 0.90, 0.82, 0.34),
    "heat": (0.85, 0.28, 0.06, 1),
    "ground": (0.88, 0.88, 0.85, 1),
    "road": (0.70, 0.70, 0.68, 1),
    "white": (0.97, 0.97, 0.97, 1),
}


def box(x, y, z, w, depth, h):
    """A box with its lowest corner at (x, y, z); sizes along X, Y and Z, in metres."""
    return cq.Solid.makeBox(w * MM, depth * MM, h * MM, cq.Vector(x * MM, y * MM, z * MM))


def rod(start, end, diameter):
    """A solid cylinder between two points, in metres."""
    a = cq.Vector(*(v * MM for v in start))
    b = cq.Vector(*(v * MM for v in end))
    return cq.Solid.makeCylinder(diameter * MM / 2, (b - a).Length, a, b - a)


def ball(centre, diameter):
    return cq.Solid.makeSphere(
        diameter * MM / 2, cq.Vector(*(v * MM for v in centre)), angleDegrees1=-90
    )


def assemble(name, parts):
    """An assembly from {part name: (list of solids, colour name)}."""
    assembly = cq.Assembly(name=name)
    for part, (solids, colour) in parts.items():
        if solids:
            shape = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))
            assembly.add(shape, name=part, color=cq.Color(*COLOURS[colour]))
    return assembly


def person(x, y):
    return [rod((x, y, 0), (x, y, 1.5), 0.36), ball((x, y, 1.66), 0.26)]


def tray(x, y, z):
    """A grow tray and its crop, with the lowest corner of the tray at (x, y, z)."""
    body = box(x, y, z, d.TRAY_D, d.TRAY_L, 0.07)
    crop = box(x + 0.05, y + 0.05, z + 0.07, d.TRAY_D - 0.1, d.TRAY_L - 0.1, 0.16)
    return body, crop


# ---- rack module

RACK_TOP = d.FIRST_LEVEL + d.LEVELS * d.LEVEL_PITCH
RACK_SIDES = (0, d.RACK_D + d.AISLE_W)  # near edge of each rack across the module
AISLE_MID = d.RACK_D + d.AISLE_W / 2
CRANE_POSITION, CRANE_LEVEL = 4, 7  # where the crane is drawn, and the slot it has emptied
POST = 0.08


def level_z(level):
    return d.FIRST_LEVEL + level * d.LEVEL_PITCH


def rack_module():
    steel, trays, crop, lights, water, tanks = [], [], [], [], [], []
    for side, rack_x in enumerate(RACK_SIDES):
        back_x = rack_x - 0.12 if side == 0 else rack_x + d.RACK_D + 0.04
        for position in range(d.POSITIONS + 1):
            y = position * d.POSITION_PITCH - POST / 2
            for x in (rack_x, rack_x + d.RACK_D - POST):
                steel.append(box(x, y, 0, POST, POST, RACK_TOP))
        for level in range(d.LEVELS):
            z = level_z(level)
            for x in (rack_x, rack_x + d.RACK_D - POST):
                steel.append(box(x, 0, z - 0.08, POST, d.RACK_L, 0.08))
            lights.append(
                box(
                    rack_x + 0.1,
                    0.1,
                    z + d.LEVEL_PITCH - 0.13,
                    d.RACK_D - 0.2,
                    d.RACK_L - 0.2,
                    0.03,
                )
            )
            water.append(box(back_x, 0, z - 0.02, 0.08, d.RACK_L, 0.06))  # return gutter
            for position in range(d.POSITIONS):
                on_crane = side == 1 and (position, level) == (CRANE_POSITION, CRANE_LEVEL)
                in_cell = side == 0 and (position, level) == (d.POSITIONS - 1, 0)
                if on_crane or in_cell:
                    continue
                body, leaves = tray(rack_x + 0.05, position * d.POSITION_PITCH + 0.05, z)
                trays.append(body)
                crop.append(leaves)
        for y in (-0.1, d.RACK_L + 0.1 - 0.08):  # feed riser at one end, return at the other
            water.append(
                rod((back_x + 0.04, y + 0.04, 0.3), (back_x + 0.04, y + 0.04, RACK_TOP), 0.09)
            )
        tanks.append(box(rack_x + 0.15, 0.2, 0, d.RACK_D - 0.3, 2.0, 0.65))  # reservoir

    # Stacker crane: floor rail, top guide rail, mast and lifting carriage.
    crane_y = CRANE_POSITION * d.POSITION_PITCH + d.POSITION_PITCH / 2
    rail_end = d.RACK_L + 2.6
    crane = [
        box(AISLE_MID - 0.05, 0, 0, 0.1, rail_end, 0.06),
        box(AISLE_MID - 0.05, 0, d.HALL_H - 0.3, 0.1, rail_end, 0.08),
        box(AISLE_MID - 0.45, crane_y - 0.8, 0.06, 0.9, 1.6, 0.25),
        box(AISLE_MID - 0.1, crane_y - 0.16, 0.3, 0.2, 0.32, d.HALL_H - 0.6),
        box(
            AISLE_MID - 0.65,
            crane_y - d.TRAY_L / 2 - 0.05,
            level_z(CRANE_LEVEL) - 0.05,
            1.3,
            d.TRAY_L + 0.1,
            0.1,
        ),
    ]
    body, leaves = tray(
        AISLE_MID - d.TRAY_D / 2, crane_y - d.TRAY_L / 2, level_z(CRANE_LEVEL) + 0.05
    )
    trays.append(body)
    crop.append(leaves)

    # Work cell at the end of the aisle: a transfer table, two robot arms and a guard frame.
    cell_y = d.RACK_L
    table_y = cell_y + 0.5
    robot = [box(AISLE_MID - 0.7, table_y, 0, 1.4, d.TRAY_L + 0.2, 0.85)]
    body, leaves = tray(AISLE_MID - d.TRAY_D / 2, table_y + 0.1, 0.85)
    trays.append(body)
    crop.append(leaves)
    for arm_x, reach in ((AISLE_MID - 1.35, 1), (AISLE_MID + 1.35, -1)):
        base = (arm_x, table_y + 1.3, 0)
        shoulder = (arm_x, table_y + 1.3, 1.0)
        elbow = (arm_x + reach * 0.35, table_y + 1.3, 1.9)
        wrist = (arm_x + reach * 1.0, table_y + 1.3, 1.45)
        robot += [
            rod(base, shoulder, 0.34),
            ball(shoulder, 0.3),
            rod(shoulder, elbow, 0.18),
            ball(elbow, 0.24),
            rod(elbow, wrist, 0.14),
            ball(wrist, 0.18),
            rod(wrist, (wrist[0], wrist[1], wrist[2] - 0.25), 0.08),
        ]
    guard = []
    for x in (0, d.MODULE_W - POST):
        for y in (cell_y + 0.1, d.MODULE_L - POST):
            guard.append(box(x, y, 0, POST, POST, 2.2))
        guard.append(box(x, cell_y + 0.1, 2.2 - POST, POST, d.WORK_CELL_L - 0.1, POST))
    guard.append(box(0, d.MODULE_L - POST, 2.2 - POST, d.MODULE_W, POST, POST))

    return assemble(
        "rack_module",
        {
            "floor": ([box(-1.6, -1.0, -0.1, d.MODULE_W + 3.2, d.MODULE_L + 2.0, 0.1)], "floor"),
            "racks": (steel, "steel"),
            "trays": (trays, "trays"),
            "crop": (crop, "crop"),
            "lights": (lights, "lights"),
            "water": (water, "water"),
            "reservoirs": (tanks, "tanks"),
            "crane": (crane, "crane"),
            "work_cell": (robot, "robot"),
            "guard": (guard, "lights"),
            "person": (person(-0.9, cell_y + 2.0), "person"),
        },
    )


# ---- whole site (plan x runs east, plan y runs south; the model's Y axis points north)


def block(spec, z, height, inset=0.0):
    """A box over a plan rectangle (x, y, width, depth), optionally shrunk on every side."""
    x, y, w, depth = spec
    return box(x + inset, -(y + depth) + inset, z, w - 2 * inset, depth - 2 * inset, height)


def shell(spec, height, wall=0.3):
    """Four walls and a flat roof around a plan rectangle."""
    x, y, w, depth = spec
    north = -y
    south = -(y + depth)
    return [
        box(x, south, 0, w, wall, height),
        box(x, north - wall, 0, w, wall, height),
        box(x, south, 0, wall, depth, height),
        box(x + w - wall, south, 0, wall, depth, height),
        box(x, south, height, w, depth, wall),
    ]


def site():
    ground = [box(40, -145, -0.3, 160, 145, 0.3)]
    road = [box(40, -21, 0, 160, 7, 0.05)]
    data_centre = [block(d.DATA_CENTRE, 0, d.DATA_CENTRE_H)]
    dx, dy, dw, dh = d.DATA_CENTRE
    for i in range(5):  # rooftop cooling units
        for j in range(2):
            data_centre.append(
                box(dx + 6 + i * 10.5, -(dy + 12 + j * 16), d.DATA_CENTRE_H, 6, 5, 1.6)
            )

    service = [block(spec, 0, d.SERVICE_H) for spec in (d.NURSERY, d.KITCHEN, d.RECOVERY)]
    kx, ky, kw, _ = d.KITCHEN
    service.append(box(kx + 6, -ky, 0, kw - 12, 3, 3.2))  # dispatch canopy
    robots = [box(kx + 10 + i * 8, -(ky - 5), 0.15, 1.0, 0.7, 0.6) for i in range(3)]

    hall, steel, crop, crane, cells = [], [], [], [], []
    for spec in (d.RACK_HALL_WEST, d.RACK_HALL_EAST):
        hall += shell(spec, d.RACK_HALL_H)
        hx, hy, hw, hh = spec
        gap = (hw - d.MODULES_PER_HALL * d.MODULE_W) / (d.MODULES_PER_HALL + 1)
        for i in range(d.MODULES_PER_HALL):
            mx = hx + gap + i * (d.MODULE_W + gap)
            north = -(hy + (hh - d.MODULE_L) / 2)  # racks run south from here
            for rack_x in RACK_SIDES:
                steel.append(
                    box(mx + rack_x, north - d.RACK_L, 0, d.RACK_D, d.RACK_L, d.FIRST_LEVEL - 0.1)
                )
                for level in range(d.LEVELS):
                    crop.append(
                        box(mx + rack_x, north - d.RACK_L, level_z(level), d.RACK_D, d.RACK_L, 0.22)
                    )
            crane.append(box(mx + AISLE_MID - 0.15, north - 12, 0, 0.3, 0.4, d.HALL_H - 0.3))
            cells.append(box(mx, north - d.MODULE_L, 0, d.MODULE_W, d.WORK_CELL_L, 2.2))

    gx, gy, gw, gh = d.GLASSHOUSE
    wall = 0.15
    glass = [
        box(gx, -(gy + gh), 0, gw, wall, d.EAVE_H),
        box(gx, -(gy + gh), 0, wall, gh, d.EAVE_H),
        box(gx + gw - wall, -(gy + gh), 0, wall, gh, d.EAVE_H),
    ]
    for i in range(int(gw / d.ROOF_SPAN)):
        x0 = gx + i * d.ROOF_SPAN
        gable = (
            cq.Workplane("XZ")
            .polyline(
                [
                    (x0 * MM, d.EAVE_H * MM),
                    ((x0 + d.ROOF_SPAN / 2) * MM, d.GLASSHOUSE_H * MM),
                    ((x0 + d.ROOF_SPAN) * MM, d.EAVE_H * MM),
                    ((x0 + d.ROOF_SPAN) * MM, (d.EAVE_H - 0.12) * MM),
                    ((x0 + d.ROOF_SPAN / 2) * MM, (d.GLASSHOUSE_H - 0.12) * MM),
                    (x0 * MM, (d.EAVE_H - 0.12) * MM),
                ]
            )
            .close()
            .extrude(-gh * MM)
            .translate((0, -gy * MM, 0))
        )
        glass.append(gable.val())
    frame = [box(gx, -(gy + gh), d.EAVE_H - 0.2, gw, 0.25, 0.2)]  # south eave beam
    for i in range(int(gw / d.ROOF_SPAN) + 1):
        x = gx + i * d.ROOF_SPAN
        frame.append(box(x - 0.1, -(gy + gh), d.EAVE_H - 0.15, 0.2, gh, 0.15))  # valley gutter
        frame.append(box(x - 0.1, -(gy + gh), 0, 0.2, 0.2, d.EAVE_H))  # south wall column
        if i < int(gw / d.ROOF_SPAN):
            ridge_x = x + d.ROOF_SPAN / 2 - 0.06
            frame.append(box(ridge_x, -(gy + gh), d.GLASSHOUSE_H - 0.05, 0.12, gh, 0.12))
    rows = int((gh - 4) / d.ROW_PITCH)
    for row in range(rows):
        y = -(gy + 2 + row * d.ROW_PITCH) - 0.5
        crop.append(box(gx + 3, y, d.GUTTER_H, gw - 6, 0.5, d.WIRE_H - d.GUTTER_H))

    # Heat loop: a header along the data centre's south wall with drops into the glasshouse,
    # and a smaller branch to each rack hall.
    heat = [rod((dx + 4, -(dy + dh) + 0.5, 9), (dx + dw - 4, -(dy + dh) + 0.5, 9), 0.8)]
    for i in range(5):
        x = dx + 8 + i * 11
        heat.append(rod((x, -(dy + dh) + 0.5, 9), (x, -(dy + dh) - 2, 9), 0.6))
        heat.append(rod((x, -(dy + dh) - 2, 9), (x, -(dy + dh) - 2, d.EAVE_H), 0.6))
    for x_from, x_to in ((dx + 2, dx - 3), (dx + dw - 2, dx + dw + 3)):
        y = -(dy + 8)
        heat.append(rod((x_from, y, d.DATA_CENTRE_H + 0.4), (x_to, y, d.DATA_CENTRE_H + 0.4), 0.5))
        heat.append(rod((x_to, y, d.DATA_CENTRE_H + 0.4), (x_to, y, d.RACK_HALL_H), 0.5))

    return assemble(
        "site",
        {
            "ground": (ground, "ground"),
            "road": (road, "road"),
            "data_centre": (data_centre, "data_centre"),
            "service_buildings": (service, "service"),
            "delivery_robots": (robots, "white"),
            "rack_structure": (steel, "steel"),
            "crop": (crop, "crop"),
            "cranes": (crane, "crane"),
            "work_cells": (cells, "crane"),
            "heat_loop": (heat, "heat"),
            "glasshouse_frame": (frame, "white"),
            "rack_halls": (hall, "hall"),
            "glasshouse": (glass, "glass"),
        },
    )


def main():
    OUT.mkdir(exist_ok=True)
    for name, assembly, tolerance in (("rack-module", rack_module(), 2), ("site", site(), 20)):
        assembly.export(str(OUT / f"{name}.glb"), tolerance=tolerance, angularTolerance=0.3)
        assembly.export(str(OUT / f"{name}.step"))
        size = assembly.toCompound().BoundingBox()
        print(f"{name}: {size.xlen / MM:.1f} x {size.ylen / MM:.1f} x {size.zlen / MM:.1f} m")
    for file in sorted(OUT.iterdir()):
        print(f"{file.name}: {file.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
