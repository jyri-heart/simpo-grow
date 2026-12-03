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


if __name__ == "__main__":
    drawing()
    print(f"wrote coverage.svg to {OUT}")
