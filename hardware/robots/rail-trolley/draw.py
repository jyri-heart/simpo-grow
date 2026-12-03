"""Generate the rail trolley drawing: `uv run python hardware/robots/rail-trolley/draw.py`."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import dimensions as d

OUT = Path(__file__).parent / "images"

INK = "#1f2733"
GREY = "#5b6474"
PAPER = "#fbfaf7"
FRAME = "#aab2bd"
DRIVE = "#2a3342"
PRINTED = "#e8590c"
RAIL = "#c2410c"
CROP = "#3f9142"
SEEN = "#2f7fd6"
MISS = "#c92a2a"
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'

# The glasshouse path, in metres; see hardware/site-concept/dimensions.py.
ROW_PITCH, WIRE_H, GUTTER_H = 1.6, 4.5, 1.0
LEAF_HALF = 0.16  # how far the leaves stand out from the middle of a row, towards the path

# The scouting plan; see robotics/trolley/src/simpo_trolley/scout.py and its simulator.
CAMERA_Y = 0.09  # lens, out from the middle of the path
CAMERA_ABOVE_PLATE = 0.18
VERTICAL_FOV = 60.0
HEIGHTS = (1.32, 1.67, 2.03, 2.38)  # camera heights of the four passes
COVERED = (1.0, 2.7)


class Sheet:
    def __init__(self, width, height, title, desc):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
            f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        ]

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, content, size=13, weight=400, anchor="start", fill=INK):
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" paint-order="stroke" stroke="{PAPER}" stroke-width="4">'
            f"{content}</text>"
        )

    def view(self, ox, floor, scale):
        return View(self, ox, floor, scale)


class View:
    """A cross-section seen along the rail: y across the path, z up, in metres."""

    def __init__(self, sheet, ox, floor, scale):
        self.sheet, self.ox, self.floor, self.s = sheet, ox, floor, scale

    def px(self, y):
        return self.ox + y * self.s

    def pz(self, z):
        return self.floor - z * self.s

    def rect(self, y, z, w, h, fill, stroke=INK, extra=""):
        self.sheet.add(
            f'<rect x="{self.px(y):.1f}" y="{self.pz(z + h):.1f}" width="{w * self.s:.1f}" '
            f'height="{h * self.s:.1f}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.2"{extra}/>'
        )

    def circle(self, y, z, r, fill, stroke=INK):
        self.sheet.add(
            f'<circle cx="{self.px(y):.1f}" cy="{self.pz(z):.1f}" r="{r * self.s:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.2"/>'
        )

    def poly(self, points, fill, stroke="none", extra=""):
        path = "M" + "L".join(f"{self.px(y):.1f} {self.pz(z):.1f}" for y, z in points) + "Z"
        self.sheet.add(f'<path d="{path}" fill="{fill}" stroke="{stroke}"{extra}/>')

    def line(self, points, stroke, width, extra=""):
        path = "M" + "L".join(f"{self.px(y):.1f} {self.pz(z):.1f}" for y, z in points)
        self.sheet.add(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linecap="round"{extra}/>'
        )

    def ground(self, y1, y2):
        self.line([(y1, 0), (y2, 0)], INK, 1.5)

    def dim_v(self, y, z1, z2, label, side=1):
        self.line([(y, z1), (y, z2)], GREY, 1)
        for z in (z1, z2):
            self.sheet.add(
                f'<circle cx="{self.px(y):.1f}" cy="{self.pz(z):.1f}" r="2.4" fill="{GREY}"/>'
            )
        anchor = "start" if side > 0 else "end"
        self.sheet.text(
            self.px(y) + side * 7, self.pz((z1 + z2) / 2) + 4, label, 12, anchor=anchor, fill=GREY
        )

    def dim_h(self, y1, y2, z, label):
        self.line([(y1, z), (y2, z)], GREY, 1)
        for y in (y1, y2):
            self.sheet.add(
                f'<circle cx="{self.px(y):.1f}" cy="{self.pz(z):.1f}" r="2.4" fill="{GREY}"/>'
            )
        self.sheet.text(
            (self.px(y1) + self.px(y2)) / 2, self.pz(z) - 7, label, 12, anchor="middle", fill=GREY
        )


def wheels(v, rise, detail=False):
    """The rear axle seen along the rail: tyres, flanges and drums, lifted by `rise`."""
    axle = d.WHEEL_D / 2 + rise
    for side in (-1, 1):
        v.rect(side * 0.215 - 0.0225, rise, 0.045, d.WHEEL_D, DRIVE, DRIVE)
        v.rect(side * 0.24 - (0 if side > 0 else 0.0075), axle - 0.065, 0.0075, 0.13, PRINTED)
        y = 0.2475 if side > 0 else -0.2975
        v.rect(y, axle - d.RAIL_DRUM_D / 2, 0.05, d.RAIL_DRUM_D, PRINTED)
    if detail:
        v.line([(-0.32, axle), (0.32, axle)], GREY, 0.8, ' stroke-dasharray="8 4 2 4"')


def chassis(v, rise):
    v.rect(-d.TROLLEY_W / 2, d.GROUND_CLEARANCE + rise, d.TROLLEY_W, d.BASE_H, FRAME)


def pipes(v):
    for side in (-1, 1):
        v.rect(side * d.PIPE_GAUGE / 2 - 0.03, 0, 0.06, d.PIPE_H - d.PIPE_D / 2, FRAME)
        v.circle(side * d.PIPE_GAUGE / 2, d.PIPE_H, d.PIPE_D / 2, RAIL)


def drawing():
    sheet = Sheet(
        1200,
        840,
        "Rail trolley between two crop rows",
        "The rail trolley seen along the rail between two rows of a high-wire crop, with the "
        "band its cameras cover, and its wheels on the floor and on the pipe rail.",
    )
    sheet.text(40, 44, "Rail trolley: what it sees, and how it stands", 24, 600)
    sheet.text(
        40,
        68,
        "Seen along the rail. Left: one path of the glasshouse, with a crop row on each side. "
        "Right: the rear axle in its two modes.",
        14,
        fill=GREY,
    )

    # ---- left: the path and what the cameras cover
    v = sheet.view(330, 800, 150)
    v.ground(-1.75, 1.75)
    row = ROW_PITCH / 2
    leaf = row - LEAF_HALF
    for side in (-1, 1):
        v.line([(side * row, GUTTER_H), (side * row, WIRE_H)], CROP, 2)
        v.rect(side * row - 0.12, GUTTER_H - 0.1, 0.24, 0.1, "#ffffff")
        v.rect(side * row - 0.02, 0, 0.04, GUTTER_H - 0.1, FRAME)
        y0 = side * row - LEAF_HALF - 0.1
        v.rect(
            y0, GUTTER_H, 2 * LEAF_HALF + 0.2, WIRE_H - GUTTER_H, CROP, CROP, ' fill-opacity="0.22"'
        )
        y = side * leaf - (0.03 if side > 0 else 0)
        v.rect(y, COVERED[0], 0.03, COVERED[1] - COVERED[0], SEEN, SEEN)
        v.rect(y, COVERED[1], 0.03, WIRE_H - COVERED[1], MISS, MISS, ' fill-opacity="0.75"')
    v.line([(-1.2, WIRE_H), (1.2, WIRE_H)], GREY, 1.2, ' stroke-dasharray="6 4"')
    sheet.text(
        v.px(0), v.pz(WIRE_H) - 8, f"crop wire, {WIRE_H * 1000:.0f}", 12, anchor="middle", fill=GREY
    )

    rise = d.RAIL_RISE
    half = math.radians(VERTICAL_FOV / 2)
    for i, height in enumerate(HEIGHTS):
        top = i == len(HEIGHTS) - 1
        reach = (leaf - CAMERA_Y) * math.tan(half)
        for side in (-1, 1):
            cam = (side * CAMERA_Y, height)
            v.poly(
                [cam, (side * leaf, height + reach), (side * leaf, height - reach)],
                SEEN,
                SEEN,
                f' fill-opacity="{0.16 if top else 0.07}" stroke-opacity="0.5" stroke-width="0.8"',
            )
            v.rect(
                side * CAMERA_Y - 0.03, height - 0.03, 0.06, 0.06, SEEN if top else "#9cc3ee", INK
            )
    pipes(v)
    wheels(v, rise)
    chassis(v, rise)
    deck = d.DECK_H + 0.012 + rise
    for side in (-1, 1):
        v.rect(side * 0.12 - 0.01, deck, 0.02, d.TROLLEY_MAST_H, FRAME)
    v.rect(-0.13, deck + d.TROLLEY_MAST_H - 0.02, 0.26, 0.02, FRAME)
    plate = HEIGHTS[-1] - CAMERA_ABOVE_PLATE
    v.rect(-0.145, plate - 0.2, 0.29, 0.2, PRINTED)
    v.rect(-0.01, plate, 0.02, CAMERA_ABOVE_PLATE - 0.03, FRAME)

    v.dim_v(1.3, 0, COVERED[0], f"{COVERED[0] * 1000:.0f}")
    v.dim_v(1.3, COVERED[0], COVERED[1], f"seen: {(COVERED[1] - COVERED[0]) * 1000:.0f}")
    v.dim_v(1.3, COVERED[1], WIRE_H, f"not seen: {(WIRE_H - COVERED[1]) * 1000:.0f}")
    v.dim_h(-row, row, 0.42, f"rows {ROW_PITCH * 1000:.0f} apart")
    v.dim_v(-1.25, 0, deck + d.TROLLEY_MAST_H, f"{(deck + d.TROLLEY_MAST_H) * 1000:.0f}", -1)
    sheet.text(v.px(-1.25) - 7, v.pz(1.2) + 20, "mast top", 12, anchor="end", fill=GREY)

    # ---- right: the axle in its two modes
    scale = 520
    for label, note, mode_rise, floor in (
        (
            "On the rail",
            f"Drums on the pipes. Tyres hang {(d.RAIL_RISE) * 1000:.0f} mm above the floor.",
            rise,
            480,
        ),
        ("On the floor", "Tyres on the concrete. Drums and flanges clear of everything.", 0.0, 790),
    ):
        w = sheet.view(905, floor, scale)
        sheet.text(680, floor - 228, label, 16, 600)
        sheet.text(680, floor - 209, note, 12.5, fill=GREY)
        w.ground(-0.4, 0.4)
        if mode_rise:
            pipes(w)
        chassis(w, mode_rise)
        wheels(w, mode_rise, detail=True)
        if mode_rise:
            w.dim_h(
                -d.PIPE_GAUGE / 2, d.PIPE_GAUGE / 2, 0.012, f"pipes {d.PIPE_GAUGE * 1000:.0f} apart"
            )
            w.dim_v(0.36, 0, mode_rise, f"{mode_rise * 1000:.0f}")
            gap = mode_rise - (d.PIPE_H - d.PIPE_D / 2)
            sheet.text(
                680,
                floor + 22,
                f"The hanging tyres pass {gap * 1000:.0f} mm above the pipe supports.",
                12.5,
                fill=GREY,
            )
        else:
            w.dim_h(-0.215, 0.215, 0.31, "tyres 430 apart")

    notes = [
        ("Blue: what four passes of the two cameras cover.", SEEN, 600),
        ("Red: the crop above the mast's reach. The heads of a", MISS, 600),
        ("high-wire crop are up there, so v0 sees fruit and", MISS, 600),
        ("lower leaves but not the growing tips.", MISS, 600),
    ]
    for i, (content, colour, weight) in enumerate(notes):
        sheet.text(680, 108 + i * 19, content, 13.5, weight, fill=colour)
    sheet.text(
        40,
        826,
        "A proposal. Not built or tested. Camera angles are placeholders. Sizes in millimetres.",
        13,
        fill=GREY,
    )

    OUT.mkdir(exist_ok=True)
    (OUT / "coverage.svg").write_text("\n".join([*sheet.parts, "</svg>"]) + "\n")


def guide_drawing():
    """The overhead guide: a section through the channel, and the mouth seen from above."""
    w, h = 1200, 640
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
        '<title id="t">Overhead guide rail of the rail trolley</title>',
        '<desc id="d">Left: cross-section of the guide channel with the roller on the mast top inside it. Right: the flared mouth of the channel seen from above, where the roller enters after the trolley has climbed the ramp.</desc>',
        f'<rect width="{w}" height="{h}" fill="{PAPER}"/>',
        f'<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="{PRINTED}"/></marker></defs>',
    ]

    def text(x, y, content, size=12.5, weight=400, anchor="start", fill=INK):
        out.append(
            f'<text x="{x:.0f}" y="{y:.0f}" {FONT} font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{content}</text>'
        )

    def shape(d, fill="none", stroke=INK, width=1.2, extra=""):
        out.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'
        )

    def dim(x1, y1, x2, y2):
        shape(f"M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}", stroke=GREY, width=1)
        for x, y in ((x1, y1), (x2, y2)):
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="2.2" fill="{GREY}"/>')

    text(40, 44, "Overhead guide rail: what keeps the trolley upright", 24, 600)
    text(
        40,
        68,
        "A steel channel above the path, open downwards. A roller on the mast top runs inside it and carries no weight.",
        14,
        fill=GREY,
    )

    # ---- left: section across the path, 3 px per mm
    text(40, 112, "Section across the path", 16, 600)
    s, cx, edge = 3.0, 330, 330  # scale, centre line, and the channel's lower edge
    half, deep, wall = 30 * s, 50 * s, 3 * s
    top = edge - deep
    shape(
        f"M{cx - half - wall} {edge}V{top - wall}H{cx + half + wall}V{edge}H{cx + half}V{top}H{cx - half}V{edge}Z",
        fill=FRAME,
    )
    shape(f"M{cx} {top - wall}V{top - wall - 40}", width=3)
    text(cx + 10, top - wall - 22, "hanger rod to the roof", 12, fill=GREY)
    bar = edge + 11 * s  # top face of the mast's top bar
    roller_low, roller_high = bar - 14 * s, bar - 44 * s
    r = 25 * s
    out.append(
        f'<rect x="{cx - r}" y="{roller_high}" width="{2 * r}" height="{30 * s}" rx="11" fill="{PRINTED}" stroke="{INK}" stroke-width="1.2"/>'
    )
    out.append(
        f'<rect x="{cx - 8 * s}" y="{roller_low}" width="{16 * s}" height="{6 * s}" fill="{PRINTED}" stroke="{INK}" stroke-width="1.2"/>'
    )
    out.append(
        f'<rect x="{cx - 35 * s}" y="{bar - 8 * s}" width="{70 * s}" height="{8 * s}" fill="{PRINTED}" stroke="{INK}" stroke-width="1.2"/>'
    )
    shape(f"M{cx} {roller_high - 10}V{bar + 18}", stroke=DRIVE, width=4)
    out.append(
        f'<rect x="{cx - 50 * s}" y="{bar}" width="{100 * s}" height="{20 * s}" fill="{FRAME}" stroke="{INK}" stroke-width="1.2"/>'
    )
    for side in (-1, 1):
        out.append(
            f'<rect x="{cx + side * 40 * s - 10 * s}" y="{bar + 20 * s}" width="{20 * s}" height="50" fill="{FRAME}" stroke="{INK}" stroke-width="1.2"/>'
        )
    text(
        cx,
        bar + 20 * s + 70,
        "mast top bar and uprights (drawn closer together than they are)",
        12,
        anchor="middle",
        fill=GREY,
    )
    right = cx + half + wall + 14
    text(right + 26, top + 30, "17 mm of headroom", 12, 600, fill=GREY)
    dim(right + 14, top, right + 14, roller_high)
    text(right, roller_high + 40, "guide-roller, printed,", 12.5, 600, fill=PRINTED)
    text(right, roller_high + 56, "50 across, on two 608 bearings", 12.5, fill=PRINTED)
    text(right, edge + 4, "channel: 60 wide inside, 50 deep", 12, 600, fill=GREY)
    text(cx + 35 * s + 12, bar - 8, "guide-mount, printed", 12.5, 600, fill=PRINTED)
    left = cx - half - wall - 14
    dim(cx - half, roller_high + 20, cx - r, roller_high + 20)
    text(left, roller_high + 24, "5 mm of play each side", 12, 600, "end", GREY)
    dim(left, edge, left, bar)
    text(left - 10, (edge + bar) / 2 + 4, "11 mm under the channel", 12, 600, "end", GREY)

    # ---- right: the mouth seen from above, 0.55 px per mm, travel to the right
    text(700, 112, "The mouth, seen from above", 16, 600)
    k, mx, my = 0.55, 880, 230  # scale, start of the flare, centre line
    flare, wide, narrow = 400 * k, 80 * k, 30 * k
    end = 1160
    for side in (-1, 1):
        shape(f"M{mx} {my + side * wide}L{mx + flare} {my + side * narrow}H{end}", width=3)
    shape(f"M{mx - 150} {my}H{end}", stroke=GREY, width=1, extra='stroke-dasharray="6 5"')
    out.append(
        f'<circle cx="{mx + 50}" cy="{my + 18}" r="{25 * k}" fill="{PRINTED}" stroke="{INK}" stroke-width="1.2"/>'
    )
    shape(
        f"M{mx - 60} {my + 18}H{mx + 26}", stroke=PRINTED, width=2.5, extra='marker-end="url(#a)"'
    )
    dim(mx - 14, my - wide, mx - 14, my + wide)
    text(mx - 24, my - wide - 8, "mouth 160 wide", 12, 600, "end", GREY)
    dim(mx, my + wide + 22, mx + flare, my + wide + 22)
    text(mx + flare / 2, my + wide + 42, "flare 400 long", 12, 600, "middle", GREY)
    text(end, my - narrow - 12, "channel 60 wide", 12, 600, "end", GREY)
    text(mx - 150, my + 40, "the roller may arrive", 12.5, fill=PRINTED)
    text(mx - 150, my + 56, "up to 55 mm off centre", 12.5, 600, fill=PRINTED)

    # the same stretch seen from the side: where the ramp ends and the mouth begins
    text(700, 380, "Where it starts, seen from the side", 16, 600)
    ry, ramp_top = 440, mx - 500 * k
    shape(f"M{ramp_top} {ry}H{end}", stroke=RAIL, width=6)
    shape(f"M{ramp_top - 70} {ry + 16}L{ramp_top} {ry}", width=4)
    text(ramp_top - 76, ry + 36, "ramp", 12.5, 600, "end", RAIL)
    text(end, ry - 12, "pipe rail", 12.5, 600, "end", RAIL)
    shape(f"M{ramp_top} {ry - 26}V{ry + 34}", stroke=GREY, width=1, extra='stroke-dasharray="4 4"')
    shape(f"M{mx} {ry - 26}V{ry + 34}", stroke=GREY, width=1, extra='stroke-dasharray="4 4"')
    text(ramp_top, ry - 32, "top of the ramp", 12, 600, "middle", GREY)
    text(mx, ry - 32, "mouth begins", 12, 600, "middle", GREY)
    dim(ramp_top, ry + 34, mx, ry + 34)
    text((ramp_top + mx) / 2, ry + 54, "500", 12, 600, "middle", GREY)
    text(mx + 14, ry + 38, "the mast is 400 behind the drums, plus 100", 12, fill=GREY)

    notes = [
        "The mouth starts where the trolley is level again after the ramp. Before that the mast top is lower and swings,",
        "and the roller is not held: the mast must be all the way down on the ramp.",
        "The channel has to follow the height of the pipes within about 10 mm, so the hangers need adjusting nuts.",
    ]
    for i, line in enumerate(notes):
        text(40, 548 + i * 19, line, 13)
    text(
        40,
        622,
        "A proposal. Not built or tested. The channel, hangers and mouth are sheet steel and are not drawn in detail. Sizes in millimetres.",
        13,
        fill=GREY,
    )
    (OUT / "guide.svg").write_text("\n".join([*out, "</svg>"]) + "\n")


if __name__ == "__main__":
    drawing()
    guide_drawing()
    print(f"wrote coverage.svg and guide.svg to {OUT}")
