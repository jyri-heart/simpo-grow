"""Build the 3D model of the prototype shelf.

    uv run --group cad python hardware/prototype-shelf/model.py

Writes STEP (for CAD programs), GLB (coloured, for web and 3D viewers) and STL (one mesh) to
the `models/` directory next to this file. Dimensions come from dimensions.py, in
centimetres; the model itself is in millimetres, as CAD programs expect.

The model shows where things go and how much room they take. Parts are simplified shapes,
not manufacturer geometry, and nothing here is meant for printing or machining yet.
"""

import math
from pathlib import Path

import cadquery as cq
from printed_parts import (
    HANGER_T,
    LED_BAR_H,
    LED_BAR_W,
    SADDLE_LEN,
    channel_saddle,
    hanger_drop,
    led_bar_hanger,
    seat_height,
)

from dimensions import (
    CHANNEL_DROP,
    CHANNEL_H,
    CHANNEL_LEN,
    CHANNEL_LIFT,
    CHANNEL_OVERHANG,
    CHANNEL_W,
    DECKS,
    POST_TOP,
    RES_D,
    RES_H,
    RES_W,
    SHELF_D,
    SHELF_W,
    SITES,
    SUPPORT_X,
)

OUT = Path(__file__).parent / "models"
MM = 10  # millimetres per centimetre

POST_D = 2.5
DECK_WIRES = 12  # wires running the length of each deck
WIRE_T = 0.5  # thickness of a deck wire
DECK_T = 2
CHANNEL_WALL = 0.3
CHANNEL_ROWS = (8, SHELF_D - 8 - CHANNEL_W)  # front edge of each channel across the depth
SITE_PITCH = (CHANNEL_LEN - 20) / (SITES - 1)
NET_POT_D = 5
RISER_X = -10
RETURN_X = SHELF_W + 9
SLOPE_DEG = math.degrees(math.atan(CHANNEL_DROP / CHANNEL_LEN))

COLOURS = {
    "frame": (0.62, 0.66, 0.71),
    "reservoir": (0.22, 0.25, 0.30),
    "lid": (0.30, 0.33, 0.38),
    "channels": (0.95, 0.95, 0.93),
    "supply": (0.16, 0.45, 0.80),
    "return": (0.42, 0.62, 0.86),
    "lights": (0.95, 0.72, 0.16),
    "fans": (0.20, 0.22, 0.26),
    "electronics": (0.84, 0.87, 0.91),
    "sensors": (0.85, 0.28, 0.06),
    "plants": (0.25, 0.57, 0.26),
    "printed": (0.91, 0.45, 0.10),
}


def box(x, y, z, w, d, h):
    """A box with its lowest corner at (x, y, z); sizes along X, Y and Z, in cm."""
    return (
        cq.Workplane("XY")
        .box(w * MM, d * MM, h * MM, centered=False)
        .translate((x * MM, y * MM, z * MM))
    )


def rod(start, end, diameter):
    """A solid cylinder between two points, in cm."""
    a = cq.Vector(*(v * MM for v in start))
    b = cq.Vector(*(v * MM for v in end))
    solid = cq.Solid.makeCylinder(diameter * MM / 2, (b - a).Length, a, b - a)
    return cq.Workplane("XY").add(solid)


def path(points, diameter):
    """A hose or pipe through a list of points, with rounded joints."""
    parts = [rod(a, b, diameter) for a, b in zip(points, points[1:], strict=False)]
    for joint in points[1:-1]:
        centre = cq.Vector(*(v * MM for v in joint))
        sphere = cq.Solid.makeSphere(diameter * MM / 2, centre, angleDegrees1=-90)
        parts.append(cq.Workplane("XY").add(sphere))
    return union(parts)


def union(parts):
    result = parts[0]
    for part in parts[1:]:
        result = result.union(part)
    return result


def channel_floor(tier, x):
    """Height of the channel's underside at position x along the shelf."""
    high = DECKS[tier] + CHANNEL_LIFT
    return high - CHANNEL_DROP * (x + CHANNEL_OVERHANG) / CHANNEL_LEN


def frame():
    parts = []
    inset = POST_D / 2
    for x in (inset, SHELF_W - inset):
        for y in (inset, SHELF_D - inset):
            parts.append(rod((x, y, 0), (x, y, POST_TOP), POST_D))
    for z in DECKS.values():
        top = z  # parts rest on the deck's upper surface
        rim = 1.2
        parts.append(box(0, 0, top - DECK_T, SHELF_W, rim, DECK_T))
        parts.append(box(0, SHELF_D - rim, top - DECK_T, SHELF_W, rim, DECK_T))
        parts.append(box(0, 0, top - DECK_T, rim, SHELF_D, DECK_T))
        parts.append(box(SHELF_W - rim, 0, top - DECK_T, rim, SHELF_D, DECK_T))
        for i in range(1, DECK_WIRES):
            y = i * SHELF_D / DECK_WIRES
            parts.append(box(0, y - WIRE_T / 2, top - WIRE_T, SHELF_W, WIRE_T, WIRE_T))
        for i in range(1, 4):
            x = i * SHELF_W / 4
            parts.append(box(x - 0.4, 0, top - 1.2, 0.8, SHELF_D, 0.7))
    return union(parts)


def reservoir():
    x, y, z = (SHELF_W - RES_W) / 2, (SHELF_D - RES_D) / 2, DECKS["bottom"]
    tub = (
        cq.Workplane("XY")
        .box(RES_W * MM, RES_D * MM, RES_H * MM, centered=False)
        .edges("|Z")
        .fillet(3 * MM)
        .faces(">Z")
        .shell(-0.3 * MM)
        .translate((x * MM, y * MM, z * MM))
    )
    lid = box(x - 1.5, y - 1.5, z + RES_H, RES_W + 3, RES_D + 3, 2)
    pump = box(x + 4, y + 14, z + 0.5, 9, 9, 7)
    return tub, lid, pump


def channel(tier, row_y):
    """One NFT channel: a hollow rectangular tube with plant holes, tilted to drain."""
    body = cq.Workplane("XY").box(CHANNEL_LEN * MM, CHANNEL_W * MM, CHANNEL_H * MM, centered=False)
    hollow = (
        cq.Workplane("XY")
        .box(
            (CHANNEL_LEN - 2 * CHANNEL_WALL) * MM,
            (CHANNEL_W - 2 * CHANNEL_WALL) * MM,
            (CHANNEL_H - 2 * CHANNEL_WALL) * MM,
            centered=False,
        )
        .translate((CHANNEL_WALL * MM,) * 3)
    )
    body = body.cut(hollow)
    for i in range(SITES):
        x = 10 + i * SITE_PITCH
        hole = rod((x, CHANNEL_W / 2, CHANNEL_H - 1), (x, CHANNEL_W / 2, CHANNEL_H + 1), NET_POT_D)
        body = body.cut(hole)
    return place_on_channel(body, tier, row_y)


def place_on_channel(shape, tier, row_y):
    """Move a shape drawn in a channel's own coordinates to that channel's place."""
    return shape.rotate((0, 0, 0), (0, 1, 0), SLOPE_DEG).translate(
        (-CHANNEL_OVERHANG * MM, row_y * MM, channel_floor(tier, -CHANNEL_OVERHANG) * MM)
    )


def saddles():
    """The printed supports under each channel, from printed_parts.py."""
    parts = []
    for tier in ("tier1", "tier2"):
        for row_y in CHANNEL_ROWS:
            for support_x in SUPPORT_X:
                saddle = channel_saddle(seat_height(support_x))
                parts.append(
                    saddle.translate(
                        (
                            support_x * MM - SADDLE_LEN / 2,
                            (row_y + CHANNEL_W / 2) * MM,
                            DECKS[tier] * MM,
                        )
                    )
                )
    return union(parts)


def plants():
    """A net pot and a rounded head of leaves at every plant site."""
    solids = []
    for tier in ("tier1", "tier2"):
        for row_y in CHANNEL_ROWS:
            for i in range(SITES):
                x = 10 + i * SITE_PITCH
                base = cq.Vector(x * MM, CHANNEL_W / 2 * MM, (CHANNEL_H + 0.6) * MM)
                head = cq.Workplane("XY").add(cq.Solid.makeSphere(5.5 * MM, base))  # a dome
                pot = rod(
                    (x, CHANNEL_W / 2, 1), (x, CHANNEL_W / 2, CHANNEL_H + 0.6), NET_POT_D - 0.2
                )
                for shape in (head, pot):
                    solids.append(place_on_channel(shape, tier, row_y).val())
    # Kept as separate solids: the heads overlap their neighbours and need no fusing.
    return cq.Workplane("XY").add(cq.Compound.makeCompound(solids))


def supply():
    """Riser from the pump up the left side, with a valved feed line into every channel."""
    res_x, res_y = (SHELF_W - RES_W) / 2, (SHELF_D - RES_D) / 2
    lid_top = DECKS["bottom"] + RES_H + 2
    mid_y = SHELF_D / 2
    top = channel_floor("tier2", -CHANNEL_OVERHANG) + CHANNEL_H + 6
    parts = [
        path(
            [
                (res_x + 8, res_y + 18, DECKS["bottom"] + 7),
                (res_x + 8, res_y + 18, lid_top + 6),
                (RISER_X, mid_y, lid_top + 6),
                (RISER_X, mid_y, top),
            ],
            1.6,
        )
    ]
    for tier in ("tier1", "tier2"):
        z = channel_floor(tier, -CHANNEL_OVERHANG) + CHANNEL_H + 5
        first, last = (row + CHANNEL_W / 2 for row in CHANNEL_ROWS)
        parts.append(path([(RISER_X, first, z), (RISER_X, last, z)], 1.6))
        for y in (first, last):
            parts.append(path([(RISER_X, y, z), (-2, y, z), (-2, y, z - 5.5)], 0.8))
            parts.append(box(-7.5, y - 1.2, z - 1.2, 2.4, 2.4, 2.4))  # valve
    return union(parts)


def drain():
    """Return pipe down the right side, collecting both channels of each tier."""
    lid_top = DECKS["bottom"] + RES_H + 2
    mid_y = SHELF_D / 2
    res_right = (SHELF_W + RES_W) / 2
    top = channel_floor("tier2", SHELF_W + CHANNEL_OVERHANG) - 2
    parts = [
        path(
            [
                (RETURN_X, mid_y, top),
                (RETURN_X, mid_y, lid_top + 12),
                (res_right - 8, mid_y, lid_top + 6),
                (res_right - 8, mid_y, lid_top - 2),
            ],
            3.6,
        )
    ]
    for tier in ("tier1", "tier2"):
        outlet_x = SHELF_W + CHANNEL_OVERHANG - 2
        z = channel_floor(tier, outlet_x) - 2
        first, last = (row + CHANNEL_W / 2 for row in CHANNEL_ROWS)
        parts.append(path([(RETURN_X, first, z), (RETURN_X, last, z)], 3.6))
        for y in (first, last):
            parts.append(path([(outlet_x, y, z + 2.5), (outlet_x, y, z), (RETURN_X, y, z)], 2.2))
    return union(parts)


def light_positions():
    """For each LED bar: the deck wire it hangs from (y) and the height of that wire's centre."""
    wire_ys = [i * SHELF_D / DECK_WIRES for i in range(1, DECK_WIRES)]
    for under in ("tier2", "top"):
        for row_y in CHANNEL_ROWS:
            centre = row_y + CHANNEL_W / 2
            wire_y = min(wire_ys, key=lambda y: abs(y - centre))
            yield wire_y, DECKS[under] - WIRE_T / 2


def lights():
    """LED bars hanging under the decks, each from the wire nearest to its channel."""
    parts = []
    bar_w, bar_h = LED_BAR_W / MM, LED_BAR_H / MM
    for wire_y, wire_z in light_positions():
        top = wire_z - hanger_drop() / MM
        parts.append(box(6, wire_y - bar_w / 2, top - bar_h, SHELF_W - 12, bar_w, bar_h))
    return union(parts)


def hangers():
    """The printed hangers that carry the LED bars, from printed_parts.py."""
    parts = []
    for wire_y, wire_z in light_positions():
        for x in (15, SHELF_W - 15):
            # The hanger is drawn flat for printing; stand it up with its length along the bar.
            upright = led_bar_hanger().rotate((0, 0, 0), (1, 1, 1), 120)
            parts.append(upright.translate((x * MM - HANGER_T / 2, wire_y * MM, wire_z * MM)))
    return union(parts)


def fans():
    parts = []
    for tier in ("tier1", "tier2"):
        body = box(SHELF_W - 6, SHELF_D / 2 - 6, DECKS[tier] + 24, 2.5, 12, 12)
        centre_z = DECKS[tier] + 30
        opening = rod(
            (SHELF_W - 7, SHELF_D / 2, centre_z), (SHELF_W - 3, SHELF_D / 2, centre_z), 10.5
        )
        hub = rod((SHELF_W - 6, SHELF_D / 2, centre_z), (SHELF_W - 3.5, SHELF_D / 2, centre_z), 4)
        parts.append(body.cut(opening).union(hub))
    return union(parts)


def electronics():
    enclosure = box(8, 10, DECKS["top"], 30, 22, 13)
    power_supply = box(50, 14, DECKS["top"], 30, 12, 9)
    return enclosure.union(power_supply)


def sensors():
    res_x, res_y = (SHELF_W - RES_W) / 2, (SHELF_D - RES_D) / 2
    lid_top = DECKS["bottom"] + RES_H + 2
    parts = []
    for x in (38, 43, 48):  # pH, EC and water temperature probes through the lid
        parts.append(rod((x, res_y + 10, lid_top - 20), (x, res_y + 10, lid_top + 4), 1.6))
    parts.append(rod((58, res_y + 28, lid_top), (58, res_y + 28, lid_top + 4), 4.5))  # level
    float_z = DECKS["bottom"] + 6
    parts.append(
        rod((res_x + RES_W - 6, res_y + 30, float_z), (res_x + RES_W + 2, res_y + 30, float_z), 2)
    )
    parts.append(box(POST_D, 1, DECKS["tier2"] + 24, 3, 2, 4))  # air temperature and humidity
    return union(parts)


def build():
    tub, lid, pump = reservoir()
    channels = union(
        [channel(tier, row_y) for tier in ("tier1", "tier2") for row_y in CHANNEL_ROWS]
    )
    parts = {
        "frame": (frame(), "frame"),
        "reservoir": (tub, "reservoir"),
        "reservoir_lid": (lid, "lid"),
        "pump": (pump, "fans"),
        "channels": (channels, "channels"),
        "printed_saddles": (saddles(), "printed"),
        "printed_hangers": (hangers(), "printed"),
        "supply": (supply(), "supply"),
        "return": (drain(), "return"),
        "lights": (lights(), "lights"),
        "fans": (fans(), "fans"),
        "electronics": (electronics(), "electronics"),
        "sensors": (sensors(), "sensors"),
        "plants": (plants(), "plants"),
    }
    assembly = cq.Assembly(name="prototype_shelf")
    for name, (shape, colour) in parts.items():
        assembly.add(shape, name=name, color=cq.Color(*COLOURS[colour]))
    return assembly


def main():
    OUT.mkdir(exist_ok=True)
    assembly = build()
    assembly.export(str(OUT / "prototype-shelf.step"))
    assembly.export(str(OUT / "prototype-shelf.glb"), tolerance=0.2, angularTolerance=0.3)
    cq.exporters.export(
        assembly.toCompound(),
        str(OUT / "prototype-shelf.stl"),
        tolerance=0.4,
        angularTolerance=0.4,
    )
    box_ = assembly.toCompound().BoundingBox()
    print(f"size: {box_.xlen / MM:.0f} x {box_.ylen / MM:.0f} x {box_.zlen / MM:.0f} cm")
    for file in sorted(OUT.iterdir()):
        print(f"{file.name}: {file.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
