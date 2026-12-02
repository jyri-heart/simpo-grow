"""Build the 3D-printable parts of the Lifter.

    uv run --group cad python hardware/robots/lifter/printed_parts.py

Writes one STL and one STEP file per part to `printed/`, and `printed/all-parts.glb` with
every part laid out together for viewing.

MEASURE YOUR OWN PARTS FIRST. The sizes under "Fits" are typical values, not measurements
of any particular product. Check each with callipers, change the number here and rebuild.
Everything is in millimetres.

The carriage plates carry the load and the forks. Printed plates are a way to get a first
lift moving, not a proven part: print them solid, inspect them often, and replace them with
5 mm aluminium plate cut to the same drawing if they flex or crack.
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "printed"

# ---- Fits: measure these on your own parts
WHEEL_SPACING = 60.0  # between the axles of two V-wheels gripping the 40 mm side of an upright
WHEEL_BOLT_D = 5.2  # M5 axle bolt
ECCENTRIC_D = 7.2  # hole for an eccentric spacer, which sets how tightly the wheels grip
BOLT_D = 5.3  # clearance for the M5 bolts into 20 mm profile
BELT_W = 15.0
BELT_T = 3.8  # thickness of the belt including its teeth
IDLER_W = 20.0  # width of the idler pulley over its flanges
GEARBOX_HOLES = (70.0, 50.0)  # mounting holes of the worm gearbox
SWITCH_HOLES = 22.0  # between the two holes of the limit switch
SWITCH_SCREW_D = 2.8  # M3 screws cut their own thread
CASTER_HOLES = (38.0, 32.0)  # top plate of the 50 mm leg caster
SCREW_D = 4.3  # clearance for M4 screws
LEG_BOLT_D = 6.4  # M6 into the 30 mm profile of the legs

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


def carriage_plate():
    """One side of the carriage: carries four V-wheels, a fork and the ends of two crossbars.

    Drawn with the mast side at the left and the fork along the bottom edge. The two rear
    wheel holes take plain axle bolts, the two front ones take eccentric spacers. Print two,
    flat and solid; they are mirror images only in which face the wheels go on.
    """
    width, height, thickness = 125.0, 215.0, 8.0
    plate = cq.Workplane("XY").box(width, height, thickness, centered=False).edges("|Z").fillet(8.0)
    rear, front = 15.0, 15.0 + WHEEL_SPACING
    plate = _drill(plate, [(rear, 70), (rear, 200)], WHEEL_BOLT_D, thickness)
    plate = _drill(plate, [(front, 70), (front, 200)], ECCENTRIC_D, thickness)
    plate = _drill(plate, [(110, 50), (110, 185)], BOLT_D, thickness)  # crossbar ends
    return _drill(plate, [(30, 10), (65, 10), (100, 10)], BOLT_D, thickness)  # fork


def belt_clamp():
    """Holds both ends of the belt on the carriage's upper crossbar.

    Each end lies in the channel, folded back on itself so its teeth mesh, and the cap
    squeezes it. Two bolts go through cap and clamp into the crossbar.
    """
    block = cq.Workplane("XY").box(50, 36, 14, centered=(True, True, False))
    channel = (
        cq.Workplane("XY")
        .box(50, BELT_W + 2 * FIT, 2 * BELT_T - 0.8, centered=(True, True, False))
        .translate((0, 0, 14 - (2 * BELT_T - 0.8)))
    )
    return _drill(block.cut(channel), [(-17, 13.5), (17, -13.5)], BOLT_D, 14)


def belt_clamp_cap():
    return _drill(_plate(50, 36, 5, corner=3), [(-17, 13.5), (17, -13.5)], BOLT_D, 5)


def idler_bracket():
    """Hangs the idler pulley under the mast's top bar. Print it on its back, ears up."""
    gap, ear, height = IDLER_W + 2 * FIT + 1, 6.0, 44.0
    width = gap + 2 * ear
    bracket = _plate(76, width, 6, corner=3)
    for side in (-1, 1):
        y = side * (gap / 2 + ear / 2)
        bracket = bracket.union(
            cq.Workplane("XY")
            .box(30, ear, height, centered=(True, True, False))
            .translate((0, y, 0))
        )
    axle = cq.Workplane("XZ").center(0, 30).circle(WHEEL_BOLT_D / 2).extrude(width, both=True)
    return _drill(bracket.cut(axle), [(-29, 0), (29, 0)], BOLT_D, 6)


def motor_plate():
    """Carries the lift gearbox on the mast's foot bar. Long slots take most small gearboxes."""
    plate = _plate(120, 100, 6)
    dx, dy = GEARBOX_HOLES[0] / 2, GEARBOX_HOLES[1] / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            slot = cq.Workplane("XY").center(sx * dx, sy * dy + 8).slot2D(16, 5.4).extrude(6)
            plate = plate.cut(slot)
    return _drill(plate, [(-45, -40), (0, -40), (45, -40)], BOLT_D, 6)  # into the foot bar


def switch_mount():
    """An angle that holds a limit switch beside an upright. Printed lying on its side."""
    outline = [(0, 0), (34, 0), (34, 4), (4, 4), (4, 30), (0, 30)]
    angle = cq.Workplane("XY").polyline(outline).close().extrude(20)
    foot = cq.Workplane("XZ").center(22, 10).circle(BOLT_D / 2).extrude(-4)
    half = SWITCH_HOLES / 2
    screws = (
        cq.Workplane("YZ")
        .pushPoints([(17 - half / 2, 10 - half / 2), (17 + half / 2, 10 + half / 2)])
        .circle(SWITCH_SCREW_D / 2)
        .extrude(4)
    )
    return angle.cut(foot).cut(screws)


def tray_riser():
    """A rail that holds a tray 70 mm up, so the forks can pass beside it and under the tray.

    Two stand side by side under the middle of every place a tray is put down: on a
    Carrier's deck, on a rack level, on a bench.
    """
    length, height = 200.0, 70.0
    riser = _plate(length, 50, 5, corner=4).union(
        cq.Workplane("XY").box(length, 16, height, centered=(True, True, False))
    )
    screws = [(sx * 80, sy * 17) for sx in (-1, 1) for sy in (-1, 1)]
    return _drill(riser, screws, SCREW_D, 5)


def leg_caster_plate(thickness=6.0):
    """Adapter between a leg caster and the underside of a leg. Its thickness sets the height."""
    plate = _plate(100, 50, thickness)
    dx, dy = CASTER_HOLES[0] / 2, CASTER_HOLES[1] / 2
    plate = _drill(
        plate, [(sx * dx, sy * dy) for sx in (-1, 1) for sy in (-1, 1)], SCREW_D, thickness
    )
    return _drill(plate, [(-40, 0), (40, 0)], LEG_BOLT_D, thickness)


def parts():
    """Every part, oriented for printing, as name -> (shape, quantity, purpose)."""
    return {
        "carriage-plate": (carriage_plate(), 2, "Side of the carriage: wheels, fork, crossbars"),
        "belt-clamp": (belt_clamp(), 1, "Holds the belt ends on the carriage"),
        "belt-clamp-cap": (belt_clamp_cap(), 1, "Squeezes the belt into the clamp"),
        "idler-bracket": (idler_bracket(), 1, "Hangs the idler pulley under the top bar"),
        "motor-plate": (motor_plate(), 1, "Carries the lift gearbox"),
        "switch-mount": (switch_mount(), 2, "Holds a limit switch"),
        "tray-riser": (tray_riser(), 2, "Holds a tray up for the forks; two per tray place"),
        "leg-caster-plate": (leg_caster_plate(), 2, "Mounts a caster under a leg tip"),
    }


def main():
    OUT.mkdir(exist_ok=True)
    layout = cq.Assembly(name="lifter_printed_parts")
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
