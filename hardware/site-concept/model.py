"""Build the 3D models of the site concept.

    uv run --group cad python hardware/site-concept/model.py

Writes two models to the `models/` directory next to this file, each as GLB (coloured, for
web and 3D viewers) and STEP (for CAD programs):

- `rack-module`: one rack module in detail, with its crane and work cell
- `rack-hall`: four modules sharing two cranes by a transfer car across the aisle ends
- `glasshouse-bay`: a few glasshouse rows in detail, with pipe rails and trolley robots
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
    "heat_return": (0.95, 0.60, 0.30, 1),
    "concrete": (0.72, 0.72, 0.70, 1),
    "fruit": (0.85, 0.20, 0.14, 1),
    "leaf": (0.20, 0.50, 0.22, 1),
    "corridor": (0.49, 0.56, 0.70, 1),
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


# ---- rack hall with a transfer car (X across the aisles, Y along them, Z up)

GUIDE_Z = d.HALL_H - 0.3  # underside of the top guide rails


def stacker(x, y, level, parts):
    """A two-mast crane centred at (x, y) on its aisle rail, with a tray at the given level."""
    half = d.CRANE_L / 2
    parts["crane"] += [
        box(x - 0.3, y - half, 0.06, 0.6, d.CRANE_L, 0.28),
        box(x - 0.08, y - half + 0.2, GUIDE_Z - 0.2, 0.16, d.CRANE_L - 0.4, 0.14),
        box(x - 0.62, y - 1.34, level_z(level) - 0.16, 1.24, 2.68, 0.1),
    ]
    for mast_y in (y - half + 0.2, y + half - 0.38):
        parts["crane"].append(box(x - 0.11, mast_y, 0.34, 0.22, 0.18, GUIDE_Z - 0.5))
    body, leaves = tray(x - d.TRAY_D / 2, y - d.TRAY_L / 2, level_z(level) - 0.06)
    parts["trays"].append(body)
    parts["crop"].append(leaves)


def transfer_car(x, parts):
    """The car at aisle centre x: a low frame on two rails, with a portal that holds the
    top of the crane, and stubs of aisle rail and guide rail for the crane to drive onto."""
    lane = d.TRANSFER_LANE_W
    y0, y1 = -lane + 0.3, -0.12  # the car fills the lane but for a gap to the rack ends
    mid = (y0 + y1) / 2
    for rail_y in (mid - d.CAR_GAUGE / 2, mid + d.CAR_GAUGE / 2):
        for wheel_x in (x - 0.55, x + 0.55):
            parts["car"].append(
                rod((wheel_x, rail_y - 0.06, 0.14), (wheel_x, rail_y + 0.06, 0.14), 0.2)
            )
    parts["car"] += [
        box(x - 0.75, y0, 0.1, 1.5, y1 - y0, 0.1),  # deck, level with the aisle floor rail
        box(x - 0.75, y0, 0.2, 0.1, 0.1, GUIDE_Z + 0.1),  # portal: two legs on the far end
        box(x + 0.65, y0, 0.2, 0.1, 0.1, GUIDE_Z + 0.1),
        box(x - 0.75, y0, GUIDE_Z + 0.2, 1.5, 0.1, 0.12),
        box(x - 0.05, y0, GUIDE_Z + 0.08, 0.1, y1 - y0, 0.12),  # arm that carries the guide stub
        box(x - 0.2, mid - 0.25, 0.2, 0.4, 0.5, 0.35),  # drive
    ]
    parts["rails"] += [
        box(x - 0.05, y0, 0.2, 0.1, y1 - y0, 0.06),  # stub of aisle rail on the deck
        box(x - 0.05, y0, GUIDE_Z, 0.1, y1 - y0, 0.08),  # stub of guide rail under the arm
    ]


def rack_hall():
    aisles = d.MODULES_PER_HALL
    width = aisles * d.MODULE_W
    lane = d.TRANSFER_LANE_W
    parts = {k: [] for k in ("steel", "trays", "crop", "lights", "rails", "crane", "car", "cell")}
    for module in range(aisles):
        x0 = module * d.MODULE_W
        mid = x0 + AISLE_MID
        for rack_x in (x0 + side for side in RACK_SIDES):
            for position in range(d.POSITIONS + 1):
                y = position * d.POSITION_PITCH - POST / 2
                for x in (rack_x, rack_x + d.RACK_D - POST):
                    parts["steel"].append(box(x, y, 0, POST, POST, RACK_TOP))
            for level in range(d.LEVELS):  # one long slab of trays and one of crop per level
                z = level_z(level)
                parts["trays"].append(box(rack_x + 0.05, 0.05, z, d.TRAY_D, d.RACK_L - 0.1, 0.07))
                parts["crop"].append(
                    box(rack_x + 0.1, 0.1, z + 0.07, d.TRAY_D - 0.1, d.RACK_L - 0.2, 0.16)
                )
                parts["lights"].append(
                    box(
                        rack_x + 0.1,
                        0.1,
                        z + d.LEVEL_PITCH - 0.13,
                        d.RACK_D - 0.2,
                        d.RACK_L - 0.2,
                        0.03,
                    )
                )
        parts["rails"] += [
            box(mid - 0.05, 0, 0.2, 0.1, d.RACK_L + 2.6, 0.06),  # aisle rail, raised to deck height
            box(mid - 0.05, 0, GUIDE_Z, 0.1, d.RACK_L + 2.6, 0.08),
        ]
        table_y = d.RACK_L + 0.5
        parts["cell"].append(box(mid - 0.7, table_y, 0, 1.4, d.TRAY_L + 0.2, 0.85))
    # the lane across the back ends of the aisles: two floor rails and a rail for the portal
    lane_mid = (-lane + 0.3 - 0.12) / 2
    for rail_y in (lane_mid - d.CAR_GAUGE / 2, lane_mid + d.CAR_GAUGE / 2):
        parts["rails"].append(box(-0.5, rail_y - 0.04, 0, width + 1.0, 0.08, 0.06))
    parts["rails"].append(box(-0.5, -lane + 0.25, GUIDE_Z + 0.34, width + 1.0, 0.2, 0.1))

    # two cranes: one at work in the first aisle, one on the car on its way to the third
    stacker(AISLE_MID, 6 * d.POSITION_PITCH, 7, parts)
    car_x = 2 * d.MODULE_W + AISLE_MID - 1.4  # between two aisles, moving
    transfer_car(car_x, parts)
    stacker(car_x, lane_mid, 2, parts)
    for solids in parts.values():
        for i, solid in enumerate(solids):
            if not isinstance(solid, cq.Shape):
                solids[i] = solid.val()
    floor = [box(-1.5, -lane - 0.5, -0.1, width + 3.0, d.MODULE_L + lane + 1.5, 0.1)]
    return assemble(
        "rack_hall",
        {
            "floor": (floor, "floor"),
            "racks": (parts["steel"], "steel"),
            "trays": (parts["trays"], "trays"),
            "crop": (parts["crop"], "crop"),
            "lights": (parts["lights"], "lights"),
            "rails": (parts["rails"], "tanks"),
            "cranes": (parts["crane"], "crane"),
            "transfer_car": (parts["car"], "robot"),
            "work_cells": (parts["cell"], "robot"),
            "person": (person(-0.9, -1.5), "person"),
        },
    )


# ---- glasshouse bay (X across the rows, Y along them, Z up)

ROW_X0 = 0.8  # position of the first crop row across the bay
BAY_W = 2 * d.ROOF_SPAN
RAIL_TOP = d.PIPE_H + d.PIPE_D / 2


def turned(solids, yaw, x, y, z=0.0):
    """Solids drawn around the origin, rotated about the vertical axis and moved into place."""
    shape = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))
    placed = shape.rotate((0, 0, 0), (0, 0, 1), yaw).translate((x * MM, y * MM, z * MM))
    return list(placed.val().Solids())


def trolley(lift):
    """A robot trolley standing on the origin, with its platform raised by `lift` metres.

    It travels along Y and reaches towards +X. Returns its parts as {colour: solids}.
    """
    half = d.PIPE_GAUGE / 2
    deck = 0.28 + lift  # underside of the working platform
    body = [box(-0.31, -0.55, 0.07, 0.62, 1.1, 0.2), box(-0.2, -0.5, 0.27, 0.4, 0.3, 0.12)]
    for wheel_y in (-0.4, 0.4):
        for side in (-1, 1):
            x = side * half
            body.append(rod((x - 0.035, wheel_y, 0.07), (x + 0.035, wheel_y, 0.07), 0.14))
            # The flange on the inside of each wheel keeps the trolley on the pipes.
            body.append(
                rod((x - side * 0.045, wheel_y, 0.07), (x - side * 0.035, wheel_y, 0.07), 0.2)
            )

    lift_parts = []
    stages = max(1, round(lift / 0.8))
    for stage in range(stages):
        low = 0.27 + stage * (deck - 0.27) / stages
        high = 0.27 + (stage + 1) * (deck - 0.27) / stages
        for x in (-0.24, 0.24):
            lift_parts.append(rod((x, -0.45, low), (x, 0.45, high), 0.04))
            lift_parts.append(rod((x, 0.45, low), (x, -0.45, high), 0.04))
    lift_parts.append(box(-0.3, -0.5, deck, 0.6, 1.0, 0.06))

    top = deck + 0.06
    shoulder = (0.1, 0.28, top + 0.35)
    elbow = (0.3, 0.28, top + 0.85)
    wrist = (0.68, 0.28, top + 0.6)
    arm = [
        rod((0.1, 0.28, top), shoulder, 0.16),
        ball(shoulder, 0.17),
        rod(shoulder, elbow, 0.09),
        ball(elbow, 0.13),
        rod(elbow, wrist, 0.07),
        ball(wrist, 0.1),
        rod(wrist, (wrist[0] + 0.14, wrist[1], wrist[2]), 0.04),
        rod((-0.2, 0.38, top), (-0.2, 0.38, top + 0.7), 0.04),  # camera mast
        box(-0.26, 0.32, top + 0.7, 0.12, 0.12, 0.08),
    ]
    crate = [box(-0.26, -0.44, top, 0.42, 0.5, 0.22)]
    fruit = [
        ball((-0.2 + 0.1 * i, -0.36 + 0.11 * j, top + 0.24), 0.09)
        for i in range(4)
        for j in range(4)
    ]
    # Guide post: a fixed post at the back with a roller that runs in the overhead guide
    # channel. Its height is given above the floor, so take off what the rail adds.
    post_top = d.GUIDE_H - RAIL_TOP
    body.append(box(-0.025, -0.6, 0.27, 0.05, 0.05, post_top - 0.27))
    body.append(rod((0, -0.575, post_top - 0.005), (0, -0.575, post_top + 0.04), 0.05))
    return {"robot": body, "crane": lift_parts, "white": arm, "service": crate, "fruit": fruit}


def glasshouse_bay():
    rows = [ROW_X0 + i * d.ROW_PITCH for i in range(d.BAY_ROWS)]
    paths = [(a + b) / 2 for a, b in zip(rows, rows[1:], strict=False)]
    row_start, row_end = 0.6, 0.6 + d.BAY_LEN
    end = row_end + 0.6

    floor = [box(-0.8, 0, -0.1, BAY_W + 1.6, end, 0.1)]
    concrete = [box(-0.8, -d.PATH_W, -0.1, BAY_W + 1.6, d.PATH_W, 0.1)]

    # Structure: columns, valley gutters, ridges and a glass roof of two gables.
    frame, glass = [], []
    for column_x in (0, d.ROOF_SPAN, BAY_W):
        for column_y in (-d.PATH_W, end / 2, end):
            frame.append(box(column_x - 0.06, column_y - 0.06, 0, 0.12, 0.12, d.EAVE_H))
        frame.append(box(column_x - 0.1, -d.PATH_W, d.EAVE_H - 0.15, 0.2, end + d.PATH_W, 0.15))
    for i in range(2):
        x0 = i * d.ROOF_SPAN
        ridge_x = x0 + d.ROOF_SPAN / 2
        frame.append(
            box(ridge_x - 0.05, -d.PATH_W, d.GLASSHOUSE_H - 0.05, 0.1, end + d.PATH_W, 0.1)
        )
        gable = (
            cq.Workplane("XZ")
            .polyline(
                [
                    (x0 * MM, d.EAVE_H * MM),
                    (ridge_x * MM, d.GLASSHOUSE_H * MM),
                    ((x0 + d.ROOF_SPAN) * MM, d.EAVE_H * MM),
                    ((x0 + d.ROOF_SPAN) * MM, (d.EAVE_H - 0.05) * MM),
                    (ridge_x * MM, (d.GLASSHOUSE_H - 0.05) * MM),
                    (x0 * MM, (d.EAVE_H - 0.05) * MM),
                ]
            )
            .close()
            .extrude(-(end + d.PATH_W) * MM)
            .translate((0, -d.PATH_W * MM, 0))
        )
        glass.append(gable.val())
    glass.append(box(0, end - 0.05, 0, BAY_W, 0.05, d.EAVE_H))  # back wall

    # Crop: hanging gutters, a wire, and plants with leaves and fruit.
    gutters, stems, leaves, fruit, lights = [], [], [], [], []
    for row_x in rows:
        gutters.append(box(row_x - 0.14, row_start, d.GUTTER_H - 0.1, 0.28, d.BAY_LEN, 0.1))
        gutters.append(rod((row_x, row_start, d.WIRE_H), (row_x, row_end, d.WIRE_H), 0.02))
        for hanger_y in (row_start + 0.2, (row_start + row_end) / 2, row_end - 0.2):
            gutters.append(
                rod((row_x, hanger_y, d.GUTTER_H), (row_x, hanger_y, d.EAVE_H - 0.15), 0.015)
            )
        lamp_y = row_start + 1.0
        while lamp_y < row_end:
            lights.append(box(row_x - 0.2, lamp_y - 0.5, d.WIRE_H + 0.45, 0.4, 1.0, 0.08))
            lamp_y += 3.0
        for n in range(int(d.BAY_LEN / d.PLANT_SPACING)):
            plant_y = row_start + (n + 0.5) * d.PLANT_SPACING
            stems.append(rod((row_x, plant_y, d.GUTTER_H), (row_x, plant_y, d.WIRE_H), 0.03))
            for k in range(11):
                z = d.GUTTER_H + 0.35 + k * 0.3
                side = 1 if (k + n) % 2 else -1
                leaves.append(
                    rod(
                        (row_x + side * 0.2, plant_y, z),
                        (row_x + side * 0.2, plant_y, z + 0.03),
                        0.36,
                    )
                )
                if k % 3 == 1:  # a truss of fruit, drawn as one shape to keep the mesh small
                    fruit.append(ball((row_x - side * 0.08, plant_y, z - 0.1), 0.13))

    # Pipe rails: in each path a supply pipe and a return pipe, joined at the far end, fed
    # from headers sunk into the edge of the concrete path so trolleys can drive across.
    supply, back, supports, guides = [], [], [], []
    for path_x in paths:
        left, right = path_x - d.PIPE_GAUGE / 2, path_x + d.PIPE_GAUGE / 2
        supply.append(rod((left, row_start, d.PIPE_H), (left, row_end, d.PIPE_H), d.PIPE_D))
        back.append(rod((right, row_start, d.PIPE_H), (right, row_end, d.PIPE_H), d.PIPE_D))
        back.append(rod((left, row_end, d.PIPE_H), (right, row_end, d.PIPE_H), d.PIPE_D))
        back += [ball((x, row_end, d.PIPE_H), d.PIPE_D) for x in (left, right)]
        supply.append(rod((left, row_start, d.PIPE_H), (left, 0.3, -0.02), d.PIPE_D))
        back.append(rod((right, row_start, d.PIPE_H), (right, 0.1, -0.02), d.PIPE_D))
        support_y = row_start + 0.4
        while support_y < row_end:
            supports.append(
                box(
                    left - 0.08,
                    support_y - 0.02,
                    0,
                    d.PIPE_GAUGE + 0.16,
                    0.04,
                    d.PIPE_H - d.PIPE_D / 2,
                )
            )
            support_y += 1.6
        # Overhead guide: a channel open downwards above the middle of the path, hung from
        # the roof structure. It starts where a trolley has finished climbing onto the pipes:
        # before that its top is lower and tilted, and would not meet the channel.
        guide_start = row_start
        for side in (-1, 1):
            guides.append(
                box(
                    path_x + side * (d.GUIDE_W / 2 + 0.002) - 0.002,
                    guide_start,
                    d.GUIDE_H,
                    0.004,
                    row_end - guide_start,
                    0.05,
                )
            )
        guides.append(
            box(
                path_x - d.GUIDE_W / 2 - 0.004,
                guide_start,
                d.GUIDE_H + 0.05,
                d.GUIDE_W + 0.008,
                row_end - guide_start,
                0.004,
            )
        )
        hanger_y = guide_start + 0.3
        while hanger_y < row_end:
            guides.append(
                rod(
                    (path_x, hanger_y, d.GUIDE_H + 0.05), (path_x, hanger_y, d.EAVE_H - 0.15), 0.012
                )
            )
            hanger_y += d.GUIDE_HANGER_PITCH
    supply.append(rod((-1.4, 0.3, -0.02), (BAY_W + 0.4, 0.3, -0.02), 0.11))
    back.append(rod((-1.4, 0.1, -0.02), (BAY_W + 0.4, 0.1, -0.02), 0.11))

    # Two trolleys: one working a row on the pipes, one crossing the concrete to the next row.
    robots = {"robot": [], "crane": [], "white": [], "service": [], "fruit": fruit}
    working = turned_parts(trolley(lift=1.9), 0, paths[1], row_start + 5.0, RAIL_TOP)
    crossing = turned_parts(trolley(lift=0.0), 90, paths[2] + 0.4, -1.5, 0.0)
    for placed in (working, crossing):
        for colour, solids in placed.items():
            robots[colour] += solids

    return assemble(
        "glasshouse_bay",
        {
            "floor": (floor, "floor"),
            "concrete_path": (concrete, "concrete"),
            "frame": (frame + supports, "steel"),
            "gutters": (gutters, "white"),
            "stems": (stems, "crop"),
            "leaves": (leaves, "leaf"),
            "fruit": (robots["fruit"], "fruit"),
            "lights": (lights, "lights"),
            "pipe_rail_supply": (supply, "heat"),
            "pipe_rail_return": (back, "heat_return"),
            "guide_rail": (guides, "steel"),
            "trolley_chassis": (robots["robot"], "robot"),
            "trolley_lift": (robots["crane"], "crane"),
            "trolley_arm": (robots["white"], "white"),
            "trolley_crate": (robots["service"], "service"),
            "person": (person(BAY_W - 1.0, -1.6), "person"),
            "glass": (glass, "glass"),
        },
    )


def turned_parts(parts, yaw, x, y, z):
    return {colour: turned(solids, yaw, x, y, z) for colour, solids in parts.items()}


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

    hall, steel, crop, crane, cells, lanes = [], [], [], [], [], []
    for spec in (d.RACK_HALL_WEST, d.RACK_HALL_EAST):
        hall += shell(spec, d.RACK_HALL_H)
        hx, hy, hw, hh = spec
        zx, zw = d.rack_zone(spec)
        gap = (zw - d.MODULES_PER_HALL * d.MODULE_W) / (d.MODULES_PER_HALL + 1)
        for i in range(d.MODULES_PER_HALL):
            mx = zx + gap + i * (d.MODULE_W + gap)
            # work cells at the north end by the corridor, racks south of them, then the lane
            cells.append(box(mx, -(hy + 0.8 + d.WORK_CELL_L), 0, d.MODULE_W, d.WORK_CELL_L, 2.2))
            north = -(hy + 0.8 + d.WORK_CELL_L)
            for rack_x in RACK_SIDES:
                steel.append(
                    box(mx + rack_x, north - d.RACK_L, 0, d.RACK_D, d.RACK_L, d.FIRST_LEVEL - 0.1)
                )
                for level in range(d.LEVELS):
                    crop.append(
                        box(mx + rack_x, north - d.RACK_L, level_z(level), d.RACK_D, d.RACK_L, 0.22)
                    )
            if i % 2 == 0:  # two cranes for four aisles
                crane.append(box(mx + AISLE_MID - 0.15, north - 12, 0, 0.3, 0.4, d.HALL_H - 0.3))
        lane_north = -(hy + 0.8 + d.MODULE_L)
        lanes.append(box(zx, lane_north - d.TRANSFER_LANE_W, 0, zw, d.TRANSFER_LANE_W, 0.08))
    corridor = [
        box(x, -(y + depth), 0, w, depth, 3.2)
        for x, y, w, depth in (d.SPINE, d.SIDE_WEST, d.SIDE_EAST)
    ]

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

    rails, trolleys = [], []
    for row in range(rows - 1):
        path_y = -(gy + 2 + (row + 0.5) * d.ROW_PITCH) - 0.25
        for offset in (-d.PIPE_GAUGE / 2, d.PIPE_GAUGE / 2):
            rails.append(
                rod(
                    (gx + 3, path_y + offset, d.PIPE_H),
                    (gx + gw - 3, path_y + offset, d.PIPE_H),
                    0.12,
                )
            )
        if row % 5 == 2:
            trolleys.append(box(gx + 20 + row * 3, path_y - 0.3, 0.2, 1.1, 0.6, 2.4))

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
            "transfer_lanes": (lanes, "road"),
            "service_corridor": (corridor, "corridor"),
            "heat_loop": (heat + rails, "heat"),
            "trolleys": (trolleys, "robot"),
            "glasshouse_frame": (frame, "white"),
            "rack_halls": (hall, "hall"),
            "glasshouse": (glass, "glass"),
        },
    )


def main():
    OUT.mkdir(exist_ok=True)
    # name, assembly, and how finely curved surfaces are meshed (mm, radians)
    models = (
        ("rack-module", rack_module(), 2, 0.3),
        ("rack-hall", rack_hall(), 4, 0.5),
        ("glasshouse-bay", glasshouse_bay(), 6, 0.9),
        ("site", site(), 20, 0.3),
    )
    for name, assembly, tolerance, angular in models:
        assembly.export(str(OUT / f"{name}.glb"), tolerance=tolerance, angularTolerance=angular)
        assembly.export(str(OUT / f"{name}.step"))
        size = assembly.toCompound().BoundingBox()
        print(f"{name}: {size.xlen / MM:.1f} x {size.ylen / MM:.1f} x {size.zlen / MM:.1f} m")
    for file in sorted(OUT.iterdir()):
        print(f"{file.name}: {file.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
