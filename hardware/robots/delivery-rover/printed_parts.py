"""Build the 3D-printable parts of the delivery rover.

    uv run --group cad python hardware/robots/delivery-rover/printed_parts.py

Writes one STL and one STEP file per part to `printed/`, and `printed/all-parts.glb` with
every part laid out together for viewing. The wheels use the Carrier's axle clamps; print
those from hardware/robots/carrier/.

MEASURE YOUR OWN PARTS FIRST. The sizes under "Fits" are typical values, not measurements
of any particular product. Solenoids and solenoid locks in particular come in many sizes.
Everything is in millimetres. Print in a material that takes sun and frost, such as ASA or
PETG; PLA goes brittle outdoors.
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "printed"

# ---- Fits: measure these on your own parts
TYRE_D = 254.0  # the 10 inch tyre the brake shoe presses on
TYRE_W = 65.0
FRAME_BOLT_D = 6.4  # M6 into the frame's 30 mm profile
BOLT_D = 5.3  # M5 into 20 mm profile
PIVOT_D = 6.2  # M6 shoulder bolt as a pivot
SOLENOID = (26.0, 21.0)  # body of the brake's pull solenoid, width and height
SOLENOID_HOLES = 16.0  # between its two mounting screws
LOCK = (54.0, 42.0, 28.0)  # body of the 12 V solenoid lock: length, width, height
LOCK_HOLES = (44.0, 32.0)
LOCK_BOLT = (10.0, 12.0)  # the lock's sliding bolt: thickness and width
SCREW_D = 3.4  # M3
FLAG_ROD_D = 6.3  # glass-fibre rod of a bicycle flag
LID_BAR = 20.0  # the lid frame, of 20 mm profile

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


def brake_shoe():
    """Presses on the tread of a front tyre: the parking brake.

    A spring pushes the shoe onto the tyre; a solenoid pulls it off while the rover has
    power and means to move. Glue a strip of rubber to the curved face. Print two, on the
    flat side.
    """
    length, height, arm = 70.0, 46.0, 60.0
    profile = (
        cq.Workplane("XY")
        .polyline([(0, 0), (length, 0), (length, height), (0, height)])
        .close()
        .extrude(TYRE_W - 10)
    )
    tyre = (
        cq.Workplane("XY")
        .center(length / 2, height + TYRE_D / 2 - 12)
        .circle(TYRE_D / 2)
        .extrude(TYRE_W - 10)
    )
    shoe = profile.cut(tyre)
    lever = (
        cq.Workplane("XY").box(arm, 18, 14, centered=(False, False, False)).translate((-arm, 0, 0))
    )
    shoe = shoe.union(lever)
    pivot = cq.Workplane("XY").center(-arm + 10, 9).circle(PIVOT_D / 2).extrude(14)
    pull = cq.Workplane("XY").center(-arm / 2, 9).circle(SCREW_D / 2 + 0.4).extrude(14)
    return shoe.cut(pivot).cut(pull)


def brake_bracket():
    """Carries a brake shoe's pivot and its solenoid on the post behind a front wheel.

    Print two, flat. The second is used turned over.
    """
    plate = _plate(120, 60, 6)
    plate = _drill(plate, [(-45, -15), (-45, 15)], FRAME_BOLT_D, 6)
    plate = _drill(plate, [(48, 0)], PIVOT_D, 6)
    boss = cq.Workplane("XY").center(48, 0).circle(9).circle(PIVOT_D / 2).extrude(12)
    plate = plate.union(boss)
    cradle = (
        cq.Workplane("XY")
        .box(SOLENOID[0] + 10, 40, SOLENOID[1] / 2 + 6, centered=(True, True, False))
        .translate((0, 0, 6))
    )
    seat = (
        cq.Workplane("XY")
        .box(SOLENOID[0] + 2 * FIT, 40, SOLENOID[1], centered=(True, True, False))
        .translate((0, 0, 12))
    )
    plate = plate.union(cradle).cut(seat)
    return _drill(plate, [(0, -SOLENOID_HOLES / 2), (0, SOLENOID_HOLES / 2)], SCREW_D, 12)


def lid_hinge():
    """Stands on the rear rail of the upper frame and carries one end of the lid frame.

    The lid frame's side bar swings on an M6 bolt through the two ears. Print two, upright.
    """
    height, gap = 112.0, LID_BAR + 2 * FIT
    foot = _plate(70, 50, 6)
    foot = _drill(foot, [(-25, 0), (25, 0)], FRAME_BOLT_D, 6)
    for y in (-(gap / 2 + 3), gap / 2 + 3):
        ear = (
            cq.Workplane("XY").box(26, 6, height, centered=(True, True, False)).translate((0, y, 0))
        )
        foot = foot.union(ear)
    pin = cq.Workplane("XZ").center(0, height - 12).circle(PIVOT_D / 2).extrude(40, both=True)
    return foot.cut(pin)


def latch_housing():
    """Holds the solenoid lock on the front rail of the upper frame, under the lid frame.

    The lock's bolt points up into the strike. Without power the bolt is out and the lid is
    locked. Print it as drawn.
    """
    wall = 4.0
    outer = (LOCK[0] + 2 * wall, LOCK[1] + 2 * wall + 30, LOCK[2] + wall)
    body = _plate(*outer, corner=4)
    pocket = (
        cq.Workplane("XY")
        .box(LOCK[0] + 2 * FIT, LOCK[1] + 2 * FIT, LOCK[2], centered=(True, True, False))
        .translate((0, 15, wall))
    )
    body = body.cut(pocket)
    dx, dy = LOCK_HOLES[0] / 2, LOCK_HOLES[1] / 2
    body = _drill(
        body, [(sx * dx, 15 + sy * dy) for sx in (-1, 1) for sy in (-1, 1)], SCREW_D, wall
    )
    body = _drill(
        body, [(-18, -outer[1] / 2 + 12), (18, -outer[1] / 2 + 12)], FRAME_BOLT_D, outer[2]
    )
    cable = cq.Workplane("YZ").center(15, wall + 8).circle(5).extrude(outer[0], both=True)
    return body.cut(cable)


def latch_strike():
    """Bolts under the front bar of the lid frame; the lock's bolt enters its slot.

    The lead-in ramp pushes the bolt back as the lid closes, so the lid locks by being shut.
    Print it as drawn.
    """
    block = _plate(60, 40, 22, corner=4)
    slot = (
        cq.Workplane("XY")
        .box(LOCK_BOLT[1] + 2, LOCK_BOLT[0] + 2, 14, centered=(True, True, False))
        .translate((0, 6, 0))
    )
    ramp = (
        cq.Workplane("YZ")
        .polyline([(-20, 0), (0, 0), (-20, 10)])
        .close()
        .extrude(LOCK_BOLT[1] / 2 + 1, both=True)
    )
    block = block.cut(slot).cut(ramp)
    return _drill(block, [(-22, 8), (22, 8)], BOLT_D, 22)


def flag_socket():
    """Holds the flag rod, with its lamp on top, on a rear corner of the upper frame."""
    base = _plate(40, 40, 6, corner=4)
    base = _drill(base, [(0, -12)], FRAME_BOLT_D, 6)
    tube = cq.Workplane("XY").center(0, 8).circle(9).extrude(45)
    base = base.union(tube)
    bore = cq.Workplane("XY").center(0, 8).circle(FLAG_ROD_D / 2).extrude(45)
    pinch = cq.Workplane("XZ").center(0, 30).circle(SCREW_D / 2 - 0.3).extrude(-20)
    return base.cut(bore).cut(pinch)


def parts():
    """Every part, oriented for printing, as name -> (shape, quantity, purpose)."""
    return {
        "brake-shoe": (brake_shoe(), 2, "Parking brake: presses on a front tyre"),
        "brake-bracket": (brake_bracket(), 2, "Carries a brake shoe and its solenoid"),
        "lid-hinge": (lid_hinge(), 2, "Hinge of the lid frame"),
        "latch-housing": (latch_housing(), 1, "Holds the solenoid lock"),
        "latch-strike": (latch_strike(), 1, "Catches the lock's bolt on the lid frame"),
        "flag-socket": (flag_socket(), 1, "Holds the flag rod"),
    }


def main():
    OUT.mkdir(exist_ok=True)
    layout = cq.Assembly(name="rover_printed_parts")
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
