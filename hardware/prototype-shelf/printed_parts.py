"""Build the 3D-printable parts of the prototype shelf.

    uv run --group cad python hardware/prototype-shelf/printed_parts.py

Writes one STL and one STEP file per part to `printed/`, and `printed/all-parts.glb` with
every part laid out together for viewing.

MEASURE YOUR OWN PARTS FIRST. The sizes under "Fits" below are typical values, not
measurements of any particular product. Shelf posts, hoses, probes and sensors vary between
makers, so check each one with callipers, change the number here and rebuild. Everything is
in millimetres.
"""

import math
from pathlib import Path

import cadquery as cq

from dimensions import (
    CHANNEL_DROP,
    CHANNEL_LEN,
    CHANNEL_LIFT,
    CHANNEL_OVERHANG,
    CHANNEL_W,
    SUPPORT_X,
)

OUT = Path(__file__).parent / "printed"
CM = 10  # millimetres per centimetre

# ---- Fits: measure these on your own parts
POST_D = 25.4  # shelf post diameter
HOSE_OD = 16.0  # outside diameter of the riser hose (13 mm bore)
RETURN_PIPE_OD = 32.0
PH_PROBE_D = 12.0
EC_PROBE_D = 12.0
TEMP_PROBE_D = 6.0  # DS18B20 probe sleeve
LEVEL_SENSOR_D = 25.0  # body of the level sensor where it passes through the mount
CHANNEL_OUTER_W = CHANNEL_W * CM
LED_BAR_W = 25.0  # LED bar cross-section: width
LED_BAR_H = 12.0  # LED bar cross-section: height
DECK_WIRE_D = 6.0  # the deck wire the LED bars hang from
SCREW_D = 4.3  # clearance hole for M4 screws

# ---- Printing allowances
FIT = 0.3  # extra room per side so parts slide on
SNAP = 0.15  # tighter allowance where a clip should grip

SLOPE_DEG = math.degrees(math.atan(CHANNEL_DROP / CHANNEL_LEN))
SADDLE_LEN = 30.0
SADDLE_WALL = 3.0
SADDLE_LIP = 12.0  # how far the sides come up the channel
SADDLE_SEAT = 4.0  # thickness of material under the channel
SADDLE_BASE = 4.0  # thickness of the plate that stands on the deck


def seat_height(support_x):
    """Height of the channel's underside above the deck at a support, in mm."""
    drop = CHANNEL_DROP * (support_x + CHANNEL_OVERHANG) / CHANNEL_LEN
    return (CHANNEL_LIFT - drop) * CM


def channel_saddle(height):
    """A cradle that holds a channel at `height` above the deck, tilted to the channel's slope.

    The channel runs along X and drops towards +X. The base is a full-width plate so it
    stands on a wire deck whichever way the wires run, and the window through the middle
    saves plastic and takes a cable tie around a deck wire. Print it standing on one end
    face, so the outline is drawn on the bed and nothing overhangs.
    """
    inner = CHANNEL_OUTER_W + 2 * FIT
    outer = inner + 2 * SADDLE_WALL
    body = (
        cq.Workplane("YZ")
        .rect(outer, height + SADDLE_LIP, centered=(True, False))
        .extrude(SADDLE_LEN)
    )
    window = (
        cq.Workplane("YZ")
        .center(0, SADDLE_BASE)
        .rect(outer - 2 * SADDLE_WALL, height - SADDLE_SEAT - SADDLE_BASE, centered=(True, False))
        .extrude(SADDLE_LEN)
    )
    pocket = (
        cq.Workplane("XY")
        .box(SADDLE_LEN * 3, inner, 100, centered=(True, True, False))
        .translate((SADDLE_LEN / 2, 0, height))
        .rotate((SADDLE_LEN / 2, 0, height), (SADDLE_LEN / 2, 1, height), SLOPE_DEG)
    )
    # A rib through the window keeps the seat from sagging under a full channel.
    rib = cq.Workplane("YZ").rect(SADDLE_WALL, height, centered=(True, False)).extrude(SADDLE_LEN)
    return body.cut(window).union(rib).cut(pocket)


def post_clip(grip_d=None, tab=False):
    """A clip that snaps onto a shelf post and carries a second clip or a mounting tab.

    With `grip_d` the second clip holds a hose or pipe of that diameter. With `tab` it carries
    a flat plate with two screw holes instead, for a small sensor board. Print it flat.
    """
    height = 15.0
    post_r = POST_D / 2 + SNAP
    post_wall = 3.2
    clip = (
        cq.Workplane("XY")
        .circle(post_r + post_wall)
        .circle(post_r)
        .extrude(height)
        .cut(
            cq.Workplane("XY")
            .box(post_r + post_wall + 1, POST_D * 0.78, height, centered=(False, True, False))
            .translate((-(post_r + post_wall + 1), 0, 0))
        )
    )
    reach = post_r + post_wall
    if tab:
        plate = (
            cq.Workplane("XY")
            .box(36, 24, 3, centered=(False, True, False))
            .translate((reach - 1.5, 0, 0))
            .faces(">Z")
            .workplane()
            .pushPoints([(reach + 12, 0), (reach + 28, 0)])
            .hole(3.2)
        )
        return clip.union(plate)
    grip_r = grip_d / 2 + SNAP
    grip_wall = 2.6
    centre = reach + grip_r + grip_wall - 1.5
    grip = (
        cq.Workplane("XY")
        .circle(grip_r + grip_wall)
        .circle(grip_r)
        .extrude(height)
        .cut(
            cq.Workplane("XY").box(
                grip_r + grip_wall + 1, grip_d * 0.72, height, centered=(False, True, False)
            )
        )
        .translate((centre, 0, 0))
    )
    # Remove the wall the two rings share only where it would block the post.
    return clip.union(grip).cut(cq.Workplane("XY").circle(post_r).extrude(height))


def probe_holder():
    """A plate for the reservoir lid that holds the pH, EC and temperature probes upright.

    Cut a slot in the lid, lay the plate over it and fix it with two M4 screws. Print it flat
    with the collars pointing up.
    """
    plate = cq.Workplane("XY").box(104, 44, 4, centered=(True, True, False)).edges("|Z").fillet(6)
    probes = ((-27, PH_PROBE_D), (0, EC_PROBE_D), (25, TEMP_PROBE_D))
    for x, diameter in probes:
        collar = cq.Workplane("XY").circle(diameter / 2 + FIT + 3).extrude(16).translate((x, 0, 0))
        plate = plate.union(collar)
    for x, diameter in probes:
        plate = plate.cut(
            cq.Workplane("XY").circle(diameter / 2 + FIT).extrude(16).translate((x, 0, 0))
        )
    for x in (-44, 44):
        plate = plate.cut(cq.Workplane("XY").circle(SCREW_D / 2).extrude(4).translate((x, 0, 0)))
    return plate


def level_sensor_mount():
    """A flanged collar that holds the level sensor looking down through the reservoir lid.

    Fix it over a hole in the lid with four M4 screws. Print it flat with the collar up.
    """
    mount = (
        cq.Workplane("XY")
        .box(58, 58, 4, centered=(True, True, False))
        .edges("|Z")
        .fillet(6)
        .union(cq.Workplane("XY").circle(LEVEL_SENSOR_D / 2 + FIT + 3).extrude(14))
        .cut(cq.Workplane("XY").circle(LEVEL_SENSOR_D / 2 + FIT).extrude(14))
    )
    for x in (-21, 21):
        for y in (-21, 21):
            mount = mount.cut(
                cq.Workplane("XY").circle(SCREW_D / 2).extrude(4).translate((x, y, 0))
            )
    return mount


HANGER_T = 12.0  # length of a hanger along the LED bar
HANGER_WALL = 2.4
HANGER_STEM = 8.0
HANGER_LIP = 2.5  # how far each lip reaches under the bar


def hanger_drop():
    """Distance from the centre of the deck wire down to the top of the LED bar."""
    return DECK_WIRE_D / 2 + SNAP + HANGER_WALL - 1 + HANGER_STEM + HANGER_WALL + FIT


def led_bar_hanger():
    """A hook that snaps over a deck wire and carries an LED bar underneath, lamps down.

    Slide two onto each bar from its ends, then press the hooks onto a deck wire that runs
    the same way as the bar. The outline is drawn in the XY plane with +Y pointing up as
    used, and the origin on the centre of the wire. Print it flat, exactly as exported.
    """
    cavity_w = LED_BAR_W + 2 * FIT
    cavity_h = LED_BAR_H + 2 * FIT
    wire_r = DECK_WIRE_D / 2 + SNAP
    ring_r = wire_r + HANGER_WALL
    cradle_top = -(ring_r - 1 + HANGER_STEM)  # top of the cradle's roof
    cavity_top = cradle_top - HANGER_WALL

    def slab(width, top, bottom, x=0.0):
        return (
            cq.Workplane("XY")
            .center(x, (top + bottom) / 2)
            .rect(width, top - bottom)
            .extrude(HANGER_T)
        )

    hook = (
        cq.Workplane("XY")
        .circle(ring_r)
        .circle(wire_r)
        .extrude(HANGER_T)
        .cut(slab(ring_r + 1, DECK_WIRE_D * 0.4, -DECK_WIRE_D * 0.4, x=(ring_r + 1) / 2))
    )
    stem = slab(5, -(ring_r - 1), cradle_top)
    cradle = (
        slab(cavity_w + 2 * HANGER_WALL, cradle_top, cavity_top - cavity_h - HANGER_WALL)
        .cut(slab(cavity_w, cavity_top, cavity_top - cavity_h))
        .cut(slab(cavity_w - 2 * HANGER_LIP, cavity_top - cavity_h, cavity_top - cavity_h - 10))
    )
    return hook.union(stem).union(cradle).cut(cq.Workplane("XY").circle(wire_r).extrude(HANGER_T))


TRAY_L, TRAY_W, TRAY_T = 200.0, 140.0, 2.6
TRAY_PITCH = 15.0  # spacing of the mounting holes
TRAY_FOOT_H = 8.0
M3_HOLE = 3.2


def electronics_tray():
    """A mounting plate with a grid of M3 holes, so any board can be fixed where it fits.

    Boards go on with M3 screws and the printed standoffs, or with cable ties through the
    holes. Four feet lift the plate so nuts and cables fit underneath; screw through the
    feet to fix the plate in the enclosure. It is exported feet up, the way it is printed.
    Turn it over to use it.
    """
    plate = (
        cq.Workplane("XY")
        .box(TRAY_L, TRAY_W, TRAY_T, centered=(True, True, False))
        .edges("|Z")
        .fillet(6)
    )
    feet = [(sx * (TRAY_L / 2 - 10), sy * (TRAY_W / 2 - 10)) for sx in (-1, 1) for sy in (-1, 1)]
    columns = int((TRAY_L - 20) / TRAY_PITCH) + 1
    rows = int((TRAY_W - 20) / TRAY_PITCH) + 1
    grid = [
        (x, y)
        for i in range(columns)
        for j in range(rows)
        for x, y in [((i - (columns - 1) / 2) * TRAY_PITCH, (j - (rows - 1) / 2) * TRAY_PITCH)]
        if all(math.hypot(x - fx, y - fy) > 9 for fx, fy in feet)
    ]
    plate = plate.faces(">Z").workplane().pushPoints(grid).hole(M3_HOLE)
    for fx, fy in feet:
        foot = (
            cq.Workplane("XY")
            .circle(6)
            .circle(SCREW_D / 2)
            .extrude(TRAY_FOOT_H)
            .translate((fx, fy, TRAY_T))
        )
        hole = cq.Workplane("XY").circle(SCREW_D / 2).extrude(TRAY_T).translate((fx, fy, 0))
        plate = plate.union(foot).cut(hole)
    return plate


def standoff():
    """A spacer that lifts a circuit board off the tray. Print one per board mounting hole."""
    return cq.Workplane("XY").circle(3.6).circle(M3_HOLE / 2).extrude(6)


def on_end(saddle):
    """Turn a saddle to stand on its end face, the way it should be printed."""
    return saddle.rotate((0, 0, 0), (0, 1, 0), -90)


def parts():
    """Every part, oriented for printing, as name -> (shape, quantity, purpose)."""
    high, low = (seat_height(x) for x in SUPPORT_X)
    return {
        "channel-saddle-high": (
            on_end(channel_saddle(high)),
            4,
            "Holds the feed end of each channel",
        ),
        "channel-saddle-low": (
            on_end(channel_saddle(low)),
            4,
            "Holds the drain end of each channel",
        ),
        "probe-holder": (probe_holder(), 1, "Holds the pH, EC and temperature probes in the lid"),
        "level-sensor-mount": (level_sensor_mount(), 1, "Holds the level sensor in the lid"),
        "post-clip-hose": (post_clip(HOSE_OD), 4, "Clips the riser hose to a shelf post"),
        "post-clip-pipe": (post_clip(RETURN_PIPE_OD), 3, "Clips the return pipe to a shelf post"),
        "post-clip-tab": (post_clip(tab=True), 1, "Carries the air sensor on a shelf post"),
        "led-bar-hanger": (led_bar_hanger(), 8, "Hangs an LED bar from a deck wire"),
        "electronics-tray": (electronics_tray(), 1, "Mounting plate for the circuit boards"),
        "standoff": (standoff(), 12, "Lifts a circuit board off the tray"),
    }


def main():
    OUT.mkdir(exist_ok=True)
    layout = cq.Assembly(name="printed_parts")
    cursor = 0.0
    print(f"{'part':<22}{'qty':>4}  {'size (mm)':<20}{'volume':>9}")
    for name, (shape, quantity, _) in parts().items():
        solid = shape.val()
        assert solid.isValid() and len(shape.solids().vals()) == 1, f"{name} is not one valid solid"
        cq.exporters.export(shape, str(OUT / f"{name}.stl"), tolerance=0.03, angularTolerance=0.15)
        cq.exporters.export(shape, str(OUT / f"{name}.step"))
        size = solid.BoundingBox()
        dims = f"{size.xlen:.0f} x {size.ylen:.0f} x {size.zlen:.0f}"
        print(f"{name:<22}{quantity:>4}  {dims:<20}{solid.Volume() / 1000:>6.0f} cm3")
        placed = shape.translate((cursor - size.xmin, 0, -size.zmin))
        layout.add(placed, name=name, color=cq.Color(0.91, 0.45, 0.10))
        cursor += size.xlen + 20
    layout.export(str(OUT / "all-parts.glb"), tolerance=0.05, angularTolerance=0.2)


if __name__ == "__main__":
    main()
