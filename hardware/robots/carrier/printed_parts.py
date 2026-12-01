"""Build the 3D-printable parts of the Carrier drive base.

    uv run --group cad python hardware/robots/carrier/printed_parts.py

Writes one STL and one STEP file per part to `printed/`, and `printed/all-parts.glb` with
every part laid out together for viewing.

MEASURE YOUR OWN PARTS FIRST. The sizes under "Fits" are typical values, not measurements
of any particular product. Hub motor axles, casters, battery packs and lidars differ between
makers. Check each with callipers, change the number here and rebuild. Everything is in
millimetres.

The axle clamps carry the weight of the robot and the torque of its motors. A printed clamp
is a way to get a first base rolling, not a proven part: print it solid, inspect it often,
and replace it with a metal one if it shows any cracking.
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "printed"

# ---- Fits: measure these on your own parts
PROFILE = 30.0  # side of the square aluminium profile
BOLT_D = 6.4  # clearance hole for the M6 bolts that go into the profile's T-nuts
AXLE_D = 16.0  # hub motor axle, across the round
AXLE_FLAT = 12.0  # hub motor axle, across its two flats
AXLE_LEN = 34.0  # length of axle gripped by the clamp
CASTER_HOLES = (45.0, 35.0)  # hole spacing of the caster's top plate
CASTER_BOLT_D = 5.3
BATTERY = (140.0, 80.0)  # footprint of the battery pack
PI_HOLES = (58.0, 49.0)  # Raspberry Pi mounting holes
SCREW_D = 4.3  # clearance hole for M4 screws

FIT = 0.3  # extra room per side so parts slide on

# ---- Tool interface v0: the mount shared by every robot and every tool
TOOL_PLATE = 180.0
TOOL_BOLT_SQUARE = 150.0  # four M6 bolts on a square of this size
TOOL_PINS = ((0.0, 60.0), (40.0, -60.0))  # two 8 mm locating pins, placed so a tool fits one way
TOOL_PIN_D = 8.2
TOOL_CABLE_D = 40.0  # opening for the power and data connector


def _plate(length, width, thickness, corner=6.0):
    return (
        cq.Workplane("XY")
        .box(length, width, thickness, centered=(True, True, False))
        .edges("|Z")
        .fillet(corner)
    )


def _holes(shape, points, diameter):
    return shape.faces(">Z").workplane().pushPoints(points).hole(diameter)


def _axle_slot(depth):
    """The hollow for half of a flatted axle: a round bar with its top and bottom cut flat."""
    round_bar = cq.Workplane("XZ").circle(AXLE_D / 2 + FIT).extrude(-AXLE_LEN)
    flats = cq.Workplane("XY").box(AXLE_D + 2, AXLE_LEN, AXLE_FLAT + 2 * FIT)
    return round_bar.translate((0, -AXLE_LEN / 2, 0)).intersect(flats).translate((0, 0, depth))


def axle_clamp(half_height):
    """One half of the clamp that grips a hub motor axle under a frame rail.

    Both halves have a trench for the axle in their top face and two bolt holes. The base
    half bolts up against the rail; the cap closes the clamp from below with the same two
    bolts. Print each with its trench facing up.
    """
    block = cq.Workplane("XY").box(70, AXLE_LEN, half_height, centered=(True, True, False))
    block = block.cut(_axle_slot(half_height))
    return _holes(block, [(-25, 0), (25, 0)], BOLT_D)


def corner_plate():
    """A flat L-shaped plate that joins two profiles at a right angle. Print it flat."""
    arm, width, thickness = 90.0, PROFILE, 5.0
    outline = [(0, 0), (arm, 0), (arm, width), (width, width), (width, arm), (0, arm)]
    plate = cq.Workplane("XY").polyline(outline).close().extrude(thickness)
    holes = [(60, width / 2), (80, width / 2), (width / 2, 60), (width / 2, 80), (15, 15)]
    return _holes(plate, holes, BOLT_D)


def caster_plate(thickness=6.0):
    """An adapter between a caster's top plate and the underside of a frame rail.

    Its thickness sets the caster's height: choose it so the base stands level.
    """
    plate = _plate(110, 60, thickness)
    dx, dy = CASTER_HOLES[0] / 2, CASTER_HOLES[1] / 2
    plate = _holes(plate, [(sx * dx, sy * dy) for sx in (-1, 1) for sy in (-1, 1)], CASTER_BOLT_D)
    return _holes(plate, [(-45, 0), (45, 0)], BOLT_D)


def battery_cradle():
    """An open tray that keeps the battery pack from sliding, with slots for a strap."""
    wall, floor, height = 3.0, 3.0, 22.0
    inner_l, inner_w = BATTERY[0] + 2 * FIT, BATTERY[1] + 2 * FIT
    outer_l, outer_w = inner_l + 2 * wall, inner_w + 2 * wall
    flange = 16.0
    cradle = _plate(outer_l, outer_w + 2 * flange, floor).union(
        cq.Workplane("XY").box(outer_l, outer_w, height, centered=(True, True, False))
    )
    cradle = cradle.cut(
        cq.Workplane("XY")
        .box(inner_l, inner_w, height, centered=(True, True, False))
        .translate((0, 0, floor))
    )
    flange_y = outer_w / 2 + flange / 2
    screws = [(sx * (outer_l / 2 - 12), sy * flange_y) for sx in (-1, 1) for sy in (-1, 1)]
    cradle = cradle.cut(cq.Workplane("XY").pushPoints(screws).circle(SCREW_D / 2).extrude(floor))
    for sy in (-1, 1):
        cradle = cradle.cut(cq.Workplane("XY").center(0, sy * flange_y).rect(26, 4).extrude(floor))
    return cradle


def pi_mount():
    """A plate with four posts for a Raspberry Pi. The posts take M2.5 self-tapping screws."""
    plate = _plate(96, 68, 3.0)
    dx, dy = PI_HOLES[0] / 2, PI_HOLES[1] / 2
    posts = [(sx * dx, sy * dy) for sx in (-1, 1) for sy in (-1, 1)]
    plate = plate.union(cq.Workplane("XY").pushPoints(posts).circle(3.2).extrude(8))
    plate = plate.cut(
        cq.Workplane("XY").pushPoints(posts).circle(1.1).extrude(6).translate((0, 0, 2))
    )
    return plate.cut(
        cq.Workplane("XY").pushPoints([(-42, 0), (42, 0)]).circle(SCREW_D / 2).extrude(3)
    )


def lidar_mount():
    """A plate with four long slots, so most small 2D lidars can be bolted on with M3 screws."""
    plate = _plate(90, 90, 4.0)
    for angle in (45, 135, 225, 315):
        slot = (
            cq.Workplane("XY")
            .center(29, 0)
            .slot2D(20, 3.4)
            .extrude(4)
            .rotate((0, 0, 0), (0, 0, 1), angle)
        )
        plate = plate.cut(slot)
    corners = [(sx * 37, sy * 37) for sx in (-1, 1) for sy in (-1, 1)]
    plate = plate.cut(cq.Workplane("XY").pushPoints(corners).circle(SCREW_D / 2).extrude(4))
    return plate.cut(cq.Workplane("XY").circle(12).extrude(4))  # cable opening


def tool_plate():
    """Tool interface v0. One goes on the robot's deck and one under each tool."""
    plate = _plate(TOOL_PLATE, TOOL_PLATE, 6.0, corner=14.0)
    half = TOOL_BOLT_SQUARE / 2
    bolts = [(sx * half, sy * half) for sx in (-1, 1) for sy in (-1, 1)]
    cuts = (
        cq.Workplane("XY")
        .pushPoints(bolts)
        .circle(BOLT_D / 2)
        .extrude(6)
        .union(cq.Workplane("XY").pushPoints(list(TOOL_PINS)).circle(TOOL_PIN_D / 2).extrude(6))
        .union(cq.Workplane("XY").circle(TOOL_CABLE_D / 2).extrude(6))
    )
    return plate.cut(cuts)


def parts():
    """Every part, oriented for printing, as name -> (shape, quantity, purpose)."""
    return {
        "axle-clamp-base": (
            axle_clamp(20.0),
            2,
            "Upper half of a wheel axle clamp, under the rail",
        ),
        "axle-clamp-cap": (axle_clamp(14.0), 2, "Lower half of a wheel axle clamp"),
        "corner-plate": (corner_plate(), 16, "Joins two profiles at a frame corner"),
        "caster-plate": (caster_plate(), 2, "Mounts a caster under the caster rail"),
        "battery-cradle": (battery_cradle(), 1, "Holds the battery pack"),
        "pi-mount": (pi_mount(), 1, "Carries the Raspberry Pi"),
        "lidar-mount": (lidar_mount(), 1, "Carries the lidar on the deck"),
        "tool-plate": (tool_plate(), 2, "Tool interface, robot side and tool side"),
    }


def main():
    OUT.mkdir(exist_ok=True)
    layout = cq.Assembly(name="carrier_printed_parts")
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
        placed = shape.translate((cursor - size.xmin, 0, -size.zmin))
        layout.add(placed, name=name, color=cq.Color(0.91, 0.45, 0.10))
        cursor += size.xlen + 20
    layout.export(str(OUT / "all-parts.glb"), tolerance=0.05, angularTolerance=0.2)


if __name__ == "__main__":
    main()
