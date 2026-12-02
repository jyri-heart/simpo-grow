"""Build the 3D-printable parts of the Tender.

    uv run --group cad python hardware/robots/tender/printed_parts.py

Writes one STL and one STEP file per part to `printed/`, and `printed/all-parts.glb` with
every part laid out together for viewing. The lift drive uses the Lifter's belt clamp,
idler bracket, motor plate and switch mounts; print those from hardware/robots/lifter/.

MEASURE YOUR OWN PARTS FIRST. The sizes under "Fits" are typical values, not measurements
of any particular product. The arm's mounting holes in particular are unknown until the arm
is built, which is why its plate has slots. Everything is in millimetres.
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "printed"

# ---- Fits: measure these on your own parts
UPRIGHT = (20.0, 40.0)  # section of the column's V-slot profile
WHEEL_SPACING = 60.0  # between the axles of two V-wheels gripping the 40 mm side
WHEEL_BOLT_D = 5.2
ECCENTRIC_D = 7.2
BOLT_D = 5.3  # M5 into 20 mm profile
POT_BODY_D = 50.0  # net pot just under its rim
POT_RIM_D = 56.0
ARM_SLOT = (22.0, 46.0)  # the arm's base screws fall somewhere between these radii
ARM_SCREW_D = 4.3
CASTER_HOLES = (30.0, 24.0)  # top plate of the small rear wheel
SCREW_D = 4.3
FRAME_BOLT_D = 6.4  # M6 into the base's 30 mm profile

# ---- Tool interface v0, as on the Carrier
TOOL_PLATE = 180.0
TOOL_BOLT_SQUARE = 150.0
TOOL_PINS = ((0.0, 60.0), (40.0, -60.0))
TOOL_PIN_D = 8.2

# ---- Pot collar: the handle every pot wears so a gripper can hold it
TAB_OFFSET = 45.0  # from the pot's centre to the middle of the tab
TAB = (3.2, 20.0, 35.0)  # thickness the fingers close on, width, height above the collar

FIT = 0.3


def _plate(length, width, thickness, corner=5.0):
    return (
        cq.Workplane("XY")
        .box(length, width, thickness, centered=(True, True, False))
        .edges("|Z")
        .fillet(corner)
    )


def _drill(shape, points, diameter, depth):
    return shape.cut(cq.Workplane("XY").pushPoints(points).circle(diameter / 2).extrude(depth))


def column_foot():
    """Stands the column on the tool interface: a plate with a socket for the upright.

    The upright is pushed into the socket and held by two bolts through it. Add two metal
    angle brackets between the upright and the plate; the socket alone is not enough.
    """
    thickness, wall, depth = 8.0, 8.0, 45.0
    foot = _plate(TOOL_PLATE, TOOL_PLATE, thickness, corner=14.0)
    inner = (UPRIGHT[0] + 2 * FIT, UPRIGHT[1] + 2 * FIT)
    socket = cq.Workplane("XY").box(
        inner[0] + 2 * wall, inner[1] + 2 * wall, thickness + depth, centered=(True, True, False)
    )
    pocket = (
        cq.Workplane("XY")
        .box(*inner, depth, centered=(True, True, False))
        .translate((0, 0, thickness))
    )
    foot = foot.union(socket).cut(pocket)
    half = TOOL_BOLT_SQUARE / 2
    bolts = [(sx * half, sy * half) for sx in (-1, 1) for sy in (-1, 1)]
    foot = _drill(foot, bolts, FRAME_BOLT_D, thickness)
    foot = _drill(foot, list(TOOL_PINS), TOOL_PIN_D, thickness)
    foot = _drill(foot, [(-55, 0)], 22.0, thickness)  # cables
    for z in (thickness + 14, thickness + 34):  # bolts through the socket and the upright
        cross = cq.Workplane("YZ").center(0, z).circle(BOLT_D / 2).extrude(40, both=True)
        foot = foot.cut(cross)
    return foot


def carriage_plate():
    """One of the two plates of the column's carriage, with four V-wheels between them.

    The wheels on one side sit on eccentric spacers. The three holes down the middle take
    the boom on one plate and the belt clamp on the other. Print two, flat and solid.
    """
    plate = _plate(100, 130, 6, corner=8)
    half = WHEEL_SPACING / 2
    plate = _drill(plate, [(-half, -45), (-half, 45)], WHEEL_BOLT_D, 6)
    plate = _drill(plate, [(half, -45), (half, 45)], ECCENTRIC_D, 6)
    return _drill(plate, [(0, -50), (0, 0), (0, 50)], BOLT_D, 6)


def arm_plate():
    """The plate the arm stands on, at the end of the boom.

    Four radial slots take the arm's base screws wherever they turn out to be. The ring of
    holes around the edge takes the boom and the spokes of the pot rack.
    """
    plate = _plate(110, 110, 6, corner=10)
    for angle in (45, 135, 225, 315):
        slot = (
            cq.Workplane("XY")
            .center((ARM_SLOT[0] + ARM_SLOT[1]) / 2, 0)
            .slot2D(ARM_SLOT[1] - ARM_SLOT[0] + ARM_SCREW_D, ARM_SCREW_D)
            .extrude(6)
            .rotate((0, 0, 0), (0, 0, 1), angle)
        )
        plate = plate.cut(slot)
    edge = [(sx * 45, sy * 20) for sx in (-1, 1) for sy in (-1, 1)]
    edge += [(sy * 20, sx * 45) for sx in (-1, 1) for sy in (-1, 1)]
    return _drill(plate, edge, BOLT_D, 6).cut(cq.Workplane("XY").circle(9).extrude(6))


def pot_seat():
    """A cup on the end of a rack spoke that carries one pot by its collar.

    The spoke, a length of 20 mm profile, bolts under the lug. The notch in the rim lets the
    collar's tab point back along the spoke, towards the arm.
    """
    height, wall = 30.0, 3.0
    outer = POT_RIM_D + 2 * FIT + 2 * wall + 8
    cup = cq.Workplane("XY").circle(outer / 2).extrude(height)
    cup = cup.cut(cq.Workplane("XY").circle(POT_BODY_D / 2 + 1.5).extrude(height))
    lug = (
        cq.Workplane("XY")
        .box(46, 24, 6, centered=(False, True, False))
        .translate((-outer / 2 - 40, 0, 0))
    )
    cup = cup.union(lug)
    cup = _drill(cup, [(-outer / 2 - 30, 0), (-outer / 2 - 12, 0)], BOLT_D, 6)
    notch = (
        cq.Workplane("XY")
        .box(outer / 2 + 2, TAB[1] + 4, 12, centered=(False, True, False))
        .translate((-outer / 2 - 1, 0, height - 12))
    )
    return cup.cut(notch)


def pot_collar():
    """The handle a pot wears: a ring under the pot's rim with an upright tab to grip.

    The gripper closes on the tab's two faces. One per pot, in every channel and tray, with
    the tab turned towards the aisle.
    """
    ring_outer = POT_RIM_D + 8
    collar = cq.Workplane("XY").circle(ring_outer / 2).extrude(3)
    arm = cq.Workplane("XY").box(TAB_OFFSET, TAB[1], 3, centered=(False, True, False))
    collar = collar.union(arm.translate((-TAB_OFFSET - 2, 0, 0)))
    collar = collar.cut(cq.Workplane("XY").circle(POT_BODY_D / 2 + FIT).extrude(3))
    tab = (
        cq.Workplane("XY")
        .box(TAB[0], TAB[1], TAB[2] + 3, centered=(True, True, False))
        .translate((-TAB_OFFSET, 0, 0))
    )
    return collar.union(tab)


def rear_stop_plate(thickness=8.0):
    """Mounts a small wheel under the rear rail to stop the robot tipping backwards.

    Choose the thickness so the wheel hangs about 5 mm above the floor.
    """
    plate = _plate(90, 44, thickness)
    dx, dy = CASTER_HOLES[0] / 2, CASTER_HOLES[1] / 2
    plate = _drill(
        plate, [(sx * dx, sy * dy) for sx in (-1, 1) for sy in (-1, 1)], SCREW_D, thickness
    )
    return _drill(plate, [(-35, 0), (35, 0)], FRAME_BOLT_D, thickness)


def parts():
    """Every part, oriented for printing, as name -> (shape, quantity, purpose)."""
    return {
        "column-foot": (column_foot(), 1, "Stands the column on the tool interface"),
        "carriage-plate": (carriage_plate(), 2, "Side of the column's carriage"),
        "arm-plate": (arm_plate(), 1, "Carries the arm and the rack spokes"),
        "pot-seat": (pot_seat(), 3, "Carries one pot on the rack"),
        "pot-collar": (pot_collar(), 1, "Handle for a pot; one per pot"),
        "rear-stop-plate": (rear_stop_plate(), 1, "Mounts the anti-tip wheel"),
    }


def main():
    OUT.mkdir(exist_ok=True)
    layout = cq.Assembly(name="tender_printed_parts")
    cursor = 0.0
    print(f"{'part':<18}{'qty':>4}  {'size (mm)':<20}{'volume':>9}")
    for name, (shape, quantity, _) in parts().items():
        solid = shape.val()
        assert solid.isValid() and len(shape.solids().vals()) == 1, f"{name} is not one valid solid"
        cq.exporters.export(shape, str(OUT / f"{name}.stl"), tolerance=0.03, angularTolerance=0.15)
        cq.exporters.export(shape, str(OUT / f"{name}.step"))
        size = solid.BoundingBox()
        dims = f"{size.xlen:.0f} x {size.ylen:.0f} x {size.zlen:.0f}"
        print(f"{name:<18}{quantity:>4}  {dims:<20}{solid.Volume() / 1000:>6.0f} cm3")
        placed = shape.translate((cursor - size.xmin, -size.ymin, -size.zmin))
        layout.add(placed, name=name, color=cq.Color(0.91, 0.45, 0.10))
        cursor += size.xlen + 20
    layout.export(str(OUT / "all-parts.glb"), tolerance=0.05, angularTolerance=0.2)


if __name__ == "__main__":
    main()
