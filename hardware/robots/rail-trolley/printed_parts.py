"""Build the 3D-printable parts of the rail trolley.

    uv run --group cad python hardware/robots/rail-trolley/printed_parts.py

Writes one STL and one STEP file per part to `printed/`, and `printed/all-parts.glb` with
every part laid out together for viewing. The mast uses the Lifter's carriage plates, belt
clamp, idler bracket, motor plate and switch mounts; print those from hardware/robots/lifter/.

MEASURE YOUR OWN PARTS FIRST. The sizes under "Fits" are typical values, not measurements
of any particular product. The screw circle on a hub motor's cover differs from one motor to
the next, and the pipe of a real glasshouse may not be 51 mm. Everything is in millimetres.
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent / "printed"

# ---- Fits: measure these on your own parts
PIPE_D = 51.0  # the heating pipe the trolley rides on
HUB_SCREW_CIRCLE = 80.0  # circle of the screws that hold the hub motor's outer cover
HUB_SCREWS = 6
HUB_SCREW_D = 4.3
HUB_CENTRE_D = 34.0  # clears the boss at the middle of the cover
BEARING_D, BEARING_W = 22.0, 7.0  # 608 bearings in the front rollers
AXLE_D = 8.2  # M8 bolt as the roller's axle
FRAME_BOLT_D = 6.4  # M6 into the chassis' 30 mm profile
BOLT_D = 5.3  # M5 into 20 mm profile
POST = 20.0  # the camera post, a length of 20 mm profile
CAMERA_HOLES = (21.0, 12.5)  # mounting holes of a small camera board
CAMERA_SCREW_D = 2.2  # M2.5 screws cut their own thread

# ---- Rail wheels: these numbers are the design, and robotics/trolley/geometry.py uses them
DRUM_D, DRUM_W = 100.0, 50.0
ROLLER_D, ROLLER_W = 80.0, 47.5
FLANGE_EXTRA, FLANGE_W = 15.0, 7.5  # how far the flange stands out from the tread, and its width

# ---- Overhead guide: these follow hardware/site-concept/dimensions.py
GUIDE_W = 60.0  # inside width of the guide channel
GUIDE_ROLLER_D, GUIDE_ROLLER_H = 50.0, 30.0
GUIDE_AXLE_OFFSET = 35.0  # the roller's axle stands this far in front of the mast's top bar
TOP_BAR_W = 40.0  # the mast's top bar, a 20 x 40 profile lying flat
SLOT_PITCH = 20.0  # between the two slots in its top face

# ---- Tool interface v0, as on the Carrier
TOOL_PLATE = 180.0
TOOL_BOLT_SQUARE = 150.0
TOOL_PINS = ((0.0, 60.0), (40.0, -60.0))
TOOL_PIN_D = 8.2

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


def _flanged(tread_d, tread_w):
    """A wheel printed flange-down: the flange, a cone that guides the pipe, then the tread."""
    flange_d = tread_d + 2 * FLANGE_EXTRA
    cone = FLANGE_EXTRA / 2  # a 63 degree face: steep enough to guide, flat enough to print
    return (
        cq.Workplane("XY")
        .circle(flange_d / 2)
        .extrude(FLANGE_W)
        .faces(">Z")
        .workplane()
        .circle(flange_d / 2)
        .workplane(offset=cone)
        .circle(tread_d / 2)
        .loft()
        .faces(">Z")
        .workplane()
        .circle(tread_d / 2)
        .extrude(tread_w - cone)
    )


def rail_drum():
    """Bolts to the outer face of a hub motor and carries the trolley on the pipe.

    The tyre still touches the floor; on the rail the drum takes over and the tyre hangs
    free. The flange sits between tyre and drum, inside the pipe. Six long screws replace
    the cover screws of the motor. Print two, flange down, with at least four perimeters.
    """
    drum = _flanged(DRUM_D, DRUM_W)
    height = FLANGE_W + DRUM_W
    drum = drum.cut(cq.Workplane("XY").circle(HUB_CENTRE_D / 2).extrude(height))
    drum = drum.cut(
        cq.Workplane("XY")
        .polarArray(HUB_SCREW_CIRCLE / 2, 0, 360, HUB_SCREWS)
        .circle(HUB_SCREW_D / 2)
        .extrude(height)
    )
    # Screw heads sit in pockets so ordinary 40 mm screws reach the motor.
    pockets = (
        cq.Workplane("XY")
        .workplane(offset=height - 30)
        .polarArray(HUB_SCREW_CIRCLE / 2, 0, 360, HUB_SCREWS)
        .circle(4.5)
        .extrude(30)
    )
    return drum.cut(pockets)


def front_roller():
    """A free wheel on two 608 bearings that carries the front of the trolley on the pipe.

    Print two, flange down.
    """
    height = FLANGE_W + ROLLER_W
    roller = _flanged(ROLLER_D, ROLLER_W)
    roller = roller.cut(cq.Workplane("XY").circle(AXLE_D / 2 + 2).extrude(height))
    seat = cq.Workplane("XY").circle(BEARING_D / 2 + FIT / 4).extrude(BEARING_W)
    # A cone above the lower seat, so its roof prints without support.
    roof = (
        cq.Workplane("XY")
        .workplane(offset=BEARING_W)
        .circle(BEARING_D / 2 + FIT / 4)
        .workplane(offset=BEARING_D / 2 - AXLE_D / 2 - 2)
        .circle(AXLE_D / 2 + 2)
        .loft()
    )
    return roller.cut(seat).cut(roof).cut(seat.translate((0, 0, height - BEARING_W)))


def roller_bracket():
    """Hangs a front roller under the chassis: a block with the roller's axle through it.

    The top bolts under the front cross beam with two M6 bolts; the M8 axle bolt passes
    through the block and is locked with a nut on each side. Print two, as drawn; the pocket roofs are short bridges.
    """
    width, depth, height = 70.0, 40.0, 78.0
    block = _plate(width, depth, height, corner=6)
    block = _drill(block, [(-22, 0), (22, 0)], FRAME_BOLT_D, height)
    # Pockets from the side so the M6 bolts need only be 30 mm long.
    for x in (-22, 22):
        pocket = cq.Workplane("XY").box(13, depth, height - 44, centered=(True, True, False))
        block = block.cut(pocket.translate((x, 0, 20)))
    axle = cq.Workplane("XZ").center(0, 20).circle(AXLE_D / 2).extrude(depth, both=True)
    return block.cut(axle)


def head_plate():
    """Fits the scouting head to the tool interface: a plate with a socket for the post."""
    thickness, wall, depth = 6.0, 6.0, 40.0
    plate = _plate(TOOL_PLATE, TOOL_PLATE, thickness, corner=14.0)
    inner = POST + 2 * FIT
    socket = cq.Workplane("XY").box(
        inner + 2 * wall, inner + 2 * wall, thickness + depth, centered=(True, True, False)
    )
    pocket = cq.Workplane("XY").box(inner, inner, depth, centered=(True, True, False))
    plate = plate.union(socket).cut(pocket.translate((0, 0, thickness)))
    half = TOOL_BOLT_SQUARE / 2
    plate = _drill(
        plate, [(sx * half, sy * half) for sx in (-1, 1) for sy in (-1, 1)], FRAME_BOLT_D, thickness
    )
    plate = _drill(plate, list(TOOL_PINS), TOOL_PIN_D, thickness)
    plate = _drill(plate, [(-50, 0)], 22.0, thickness)  # cables
    for z in (thickness + 12, thickness + 30):
        plate = plate.cut(cq.Workplane("YZ").center(0, z).circle(BOLT_D / 2).extrude(40, both=True))
    return plate


def camera_bar():
    """Carries the two cameras back to back, one facing each row, on top of the post.

    Each end has an upright face with the camera's four holes; the slot beside it takes a
    strip light. Print it flat, as drawn.
    """
    length, width, thickness, face_h = 210.0, 50.0, 5.0, 40.0
    bar = _plate(length, width, thickness, corner=6)
    bar = _drill(bar, [(0, 0)], BOLT_D, thickness)
    for side in (-1, 1):
        face = cq.Workplane("XY").box(5, width, face_h + thickness, centered=(True, True, False))
        bar = bar.union(face.translate((side * (length / 2 - 2.5), 0, 0)))
        dy, dz = CAMERA_HOLES[0] / 2, CAMERA_HOLES[1] / 2
        for y in (-dy, dy):
            for z in (-dz, dz):
                hole = (
                    cq.Workplane("YZ")
                    .center(y, thickness + face_h / 2 + z)
                    .circle(CAMERA_SCREW_D / 2)
                    .extrude(length, both=True)
                )
                bar = bar.cut(hole.intersect(face.translate((side * (length / 2 - 2.5), 0, 0))))
        slot = cq.Workplane("XY").center(side * 60, 0).slot2D(40, 4.3).extrude(thickness)
        bar = bar.cut(slot)
    return bar


def guide_roller():
    """Runs inside the overhead guide channel and keeps the trolley upright.

    A plain wheel on two 608 bearings, on a vertical M8 bolt. Rounded at both ends so that
    it finds its way into the mouth of the channel. Print one, either end down.
    """
    roller = cq.Workplane("XY").circle(GUIDE_ROLLER_D / 2).extrude(GUIDE_ROLLER_H)
    roller = roller.edges().chamfer(4.0)
    roller = roller.cut(cq.Workplane("XY").circle(AXLE_D / 2 + 2).extrude(GUIDE_ROLLER_H))
    seat = cq.Workplane("XY").circle(BEARING_D / 2 + FIT / 4).extrude(BEARING_W)
    roof = (
        cq.Workplane("XY")
        .workplane(offset=BEARING_W)
        .circle(BEARING_D / 2 + FIT / 4)
        .workplane(offset=BEARING_D / 2 - AXLE_D / 2 - 2)
        .circle(AXLE_D / 2 + 2)
        .loft()
    )
    return roller.cut(seat).cut(roof).cut(seat.translate((0, 0, GUIDE_ROLLER_H - BEARING_W)))


def guide_mount():
    """Bolts flat onto the mast's top bar and holds the guide roller's axle beside it.

    Four M5 bolts into the bar's two slots. The axle is an M8 bolt down through the roller
    and the boss, with its nut under the part of the plate that overhangs the bar. Print one,
    plate down.
    """
    length, width, thickness = TOP_BAR_W + 30.0, 70.0, 8.0
    plate = _plate(length, width, thickness).translate((15.0, 0, 0))
    boss = (
        cq.Workplane("XY")
        .workplane(offset=thickness)
        .center(GUIDE_AXLE_OFFSET, 0)
        .circle(8.0)
        .extrude(6.0)
    )
    mount = plate.union(boss)
    slots = [(x, y) for x in (-SLOT_PITCH / 2, SLOT_PITCH / 2) for y in (-25.0, 25.0)]
    mount = _drill(mount, slots, BOLT_D, thickness)
    return _drill(mount, [(GUIDE_AXLE_OFFSET, 0)], AXLE_D, thickness + 6.0)


def parts():
    """Every part, oriented for printing, as name -> (shape, quantity, purpose)."""
    return {
        "rail-drum": (rail_drum(), 2, "Drives on the pipe, bolted to a hub motor"),
        "front-roller": (front_roller(), 2, "Carries the front on the pipe"),
        "roller-bracket": (roller_bracket(), 2, "Hangs a front roller under the chassis"),
        "head-plate": (head_plate(), 1, "Fits the camera post to the tool interface"),
        "camera-bar": (camera_bar(), 1, "Carries the two cameras"),
        "guide-roller": (guide_roller(), 1, "Runs in the overhead guide channel"),
        "guide-mount": (guide_mount(), 1, "Holds the guide roller on the mast top"),
    }


def main():
    OUT.mkdir(exist_ok=True)
    layout = cq.Assembly(name="trolley_printed_parts")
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
