"""Generate the Lifter layout drawing: `uv run python hardware/robots/lifter/draw.py`."""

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
TRAY = "#ffffff"
CROP = "#3f9142"
SAFE = "#2f7fd6"
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'
S = 300  # pixels per metre

FRONT = d.BASE_L / 2
LOW = d.GROUND_CLEARANCE
DRIVE_X = -0.14
CASTER_X = FRONT + d.LEG_L - 0.03
FORK_H = 1.03  # fork height shown


def layout():
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" width="1200" height="800" '
        'role="img" aria-labelledby="t d">',
        '<title id="t">Lifter layout</title><desc id="d">Side and top views of the Lifter with '
        "its main dimensions and the footprint it stands on.</desc>",
        f'<rect width="1200" height="800" fill="{PAPER}"/>',
    ]

    def text(x, y, content, size=13, weight=400, anchor="start", fill=INK):
        parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{content}</text>'
        )

    def rect(x, y, w, h, fill, stroke=INK, dash=""):
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.2"{dash}/>'
        )

    def dim(x1, y1, x2, y2, label, side=1):
        """A dimension line between two pixel points, with its label beside the middle."""
        parts.append(
            f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{GREY}" stroke-width="1"/>'
        )
        for x, y in ((x1, y1), (x2, y2)):
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{GREY}"/>')
        if abs(y2 - y1) < 1:
            text(
                (x1 + x2) / 2, y1 + (16 if side > 0 else -7), label, 12, anchor="middle", fill=GREY
            )
        else:
            anchor = "start" if side > 0 else "end"
            text(x1 + 8 * side, (y1 + y2) / 2 + 4, label, 12, anchor=anchor, fill=GREY)

    text(40, 44, "Lifter layout", 24, 600)
    text(
        40,
        68,
        "A Carrier drive base on two legs that reach under the load, with a mast in front. Sizes in millimetres.",
        14,
        fill=GREY,
    )

    # ---- side view
    ox, floor = 150, 700

    def sx(x):
        return ox + (x + FRONT) * S

    def sz(z):
        return floor - z * S

    def side(x, z, w, h, fill, **kw):
        rect(sx(x), sz(z + h), w * S, h * S, fill, **kw)

    def wheel(x, diameter, fill=DRIVE):
        r = diameter / 2 * S
        parts.append(f'<circle cx="{sx(x):.1f}" cy="{floor - r:.1f}" r="{r:.1f}" fill="{fill}"/>')

    text(ox, 100, "Side view", 15, 600)
    parts.append(
        f'<path d="M{ox - 60} {floor}H{sx(CASTER_X) + 70}" stroke="{INK}" stroke-width="1.5"/>'
    )
    mast_top = LOW + d.MAST_H
    brace = (
        f"M{sx(FRONT + 0.05):.1f} {sz(0.95):.1f}L{sx(-FRONT + 0.015):.1f} {sz(LOW + d.BASE_H):.1f}"
    )
    parts.append(f'<path d="{brace}" stroke="{FRAME}" stroke-width="9" stroke-linecap="round"/>')
    parts.append(f'<path d="{brace}" stroke="{INK}" stroke-width="1" fill="none" opacity="0.4"/>')
    side(-FRONT, LOW, d.BASE_L, d.BASE_H, FRAME)
    wheel(DRIVE_X, d.WHEEL_D)
    side(FRONT - 0.03, LOW - 0.03, d.LEG_L + 0.03, 0.03, FRAME)  # leg
    wheel(CASTER_X, d.LEG_CASTER_D)
    side(FRONT + 0.03, LOW, 0.04, d.MAST_H, FRAME)  # mast
    side(FRONT + 0.015, LOW + 0.03, 0.07, 0.16, DRIVE)  # gearbox and motor
    side(FRONT + 0.005, FORK_H - 0.02, 0.125, 0.215, PRINTED)  # carriage plate
    side(FRONT + 0.005, FORK_H - 0.02, d.FORK_L, 0.02, FRAME)  # fork
    tray_x = FRONT + 0.12
    side(tray_x, FORK_H, d.LIFTER_TRAY_L, 0.06, TRAY)
    for i in range(6):
        parts.append(
            f'<ellipse cx="{sx(tray_x + 0.05 + i * 0.08):.1f}" cy="{sz(FORK_H + 0.1):.1f}" rx="13" ry="11" fill="{CROP}"/>'
        )
    # the range the forks travel
    for z, label in ((d.FORK_MIN, "lowest"), (d.FORK_MAX, "highest")):
        side(
            FRONT + 0.005,
            z - 0.02,
            d.FORK_L,
            0.02,
            "none",
            stroke=SAFE,
            dash=' stroke-dasharray="5 4"',
        )
        text(
            sx(FRONT + d.FORK_L) + 8,
            sz(z - 0.01) + 4,
            f"forks {label}: {z * 1000:.0f}",
            12,
            fill=SAFE,
        )
    dim(sx(-FRONT) - 40, floor, sx(-FRONT) - 40, sz(mast_top), f"{mast_top * 1000:.0f}", -1)
    dim(
        sx(-FRONT),
        floor + 26,
        sx(FRONT + d.FORK_L + 0.005),
        floor + 26,
        f"{(d.BASE_L + d.FORK_L + 0.005) * 1000:.0f} overall",
    )
    dim(
        sx(DRIVE_X),
        floor + 50,
        sx(CASTER_X),
        floor + 50,
        f"{(CASTER_X - DRIVE_X) * 1000:.0f} between drive wheels and leg casters",
    )

    # ---- top view
    tx, ty = 700, 290

    def top(x, y, w, h, fill, **kw):
        rect(tx + (x + FRONT) * S, ty - (y + h) * S, w * S, h * S, fill, **kw)

    text(tx - 60, 100, "Top view", 15, 600)
    leg_y = d.LEG_INNER_W / 2
    top(-FRONT, -d.BASE_W / 2, d.BASE_L, d.BASE_W, FRAME)
    for sgn in (-1, 1):
        y = d.BASE_W / 2 + 0.008 if sgn > 0 else -d.BASE_W / 2 - 0.053
        top(DRIVE_X - d.WHEEL_D / 2, y, d.WHEEL_D, 0.045, DRIVE)
        top(FRONT, leg_y if sgn > 0 else -leg_y - 0.03, d.LEG_L, 0.03, FRAME)
        top(FRONT + 0.03, sgn * 0.12 - 0.01, 0.04, 0.02, DRIVE)  # mast upright
        top(FRONT + 0.005, 0.145 if sgn > 0 else -0.165, d.FORK_L, 0.02, FRAME)
        top(FRONT + 0.005, 0.137 if sgn > 0 else -0.145, 0.125, 0.008, PRINTED)
    top(FRONT - 0.03, -leg_y - 0.03, 0.03, d.LEG_INNER_W + 0.06, FRAME)
    top(
        tray_x,
        -d.LIFTER_TRAY_W / 2,
        d.LIFTER_TRAY_L,
        d.LIFTER_TRAY_W,
        "none",
        stroke=CROP,
        dash=' stroke-dasharray="6 4"',
    )
    text(
        tx + (tray_x + FRONT + d.LIFTER_TRAY_L / 2) * S,
        ty + 4,
        "tray",
        12,
        anchor="middle",
        fill=CROP,
    )
    # footprint: the four points the robot stands on
    half_track, caster_y = 0.2555, leg_y + 0.015
    corners = [
        (DRIVE_X, half_track),
        (CASTER_X, caster_y),
        (CASTER_X, -caster_y),
        (DRIVE_X, -half_track),
    ]
    points = " ".join(f"{tx + (x + FRONT) * S:.1f},{ty - y * S:.1f}" for x, y in corners)
    parts.append(
        f'<polygon points="{points}" fill="{SAFE}" fill-opacity="0.08" stroke="{SAFE}" stroke-width="1.6" stroke-dasharray="8 5"/>'
    )
    edge = ty + (leg_y + 0.03) * S
    dim(
        tx + d.BASE_L * S,
        edge + 24,
        tx + (d.BASE_L + d.LEG_L) * S,
        edge + 24,
        f"legs {d.LEG_L * 1000:.0f}",
    )
    right = tx + (d.BASE_L + d.LEG_L) * S + 30
    dim(right, ty - leg_y * S, right, ty + leg_y * S, f"{d.LEG_INNER_W * 1000:.0f} clear", 1)
    dim(tx - 40, ty - (leg_y + 0.03) * S, tx - 40, edge, f"{(d.LEG_INNER_W + 0.06) * 1000:.0f}", -1)

    notes = [
        ("The dashed blue outline is the footprint.", SAFE, 600),
        (
            "The load sits inside it at every fork height, so it cannot tip the robot forward",
            INK,
            400,
        ),
        ("while standing. The tipping estimates are in the README.", INK, 400),
        ("", INK, 400),
        ("What the place a tray is taken from must provide:", INK, 600),
        (
            "an opening at least 700 mm wide at floor level, free floor under it for the legs,",
            INK,
            400,
        ),
        ("and the tray on two risers with 70 mm of room beneath it for the forks.", INK, 400),
    ]
    for i, (line, colour, weight) in enumerate(notes):
        text(tx - 60, 520 + i * 21, line, 13.5, weight, fill=colour)
    text(40, 786, "A proposal. Not built or tested.", 13, fill=GREY)

    OUT.mkdir(exist_ok=True)
    (OUT / "layout.svg").write_text("\n".join([*parts, "</svg>"]) + "\n")


if __name__ == "__main__":
    layout()
    print(f"wrote layout.svg to {OUT}")
