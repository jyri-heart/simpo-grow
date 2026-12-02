"""Generate the Tender reach drawing: `uv run python hardware/robots/tender/draw.py`."""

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
CROP = "#3f9142"
REACH = "#2f7fd6"
MISS = "#c92a2a"
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'
S = 340  # pixels per metre

# The prototype shelf, in metres; see hardware/prototype-shelf/dimensions.py.
HALF_WIDTH, GAP = 0.28, 0.05
SHELF_FRONT, SHELF_DEPTH = HALF_WIDTH + GAP, 0.45
DECKS = (0.10, 0.70, 1.20, 1.70)
ROWS = (0.13, 0.32)
SHOULDER, UPPER, FORE, HAND = d.SMALL_ARM
WORKING_REACH = 0.8 * (UPPER + FORE) + HAND
FOLD_LIMIT = 0.24  # nearest the level hand can come to the arm's axis


def reach():
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" width="1200" height="800" '
        'role="img" aria-labelledby="t d">',
        '<title id="t">Tender reach</title><desc id="d">The Tender seen from behind, beside the '
        "prototype shelf, with the band its gripper can reach at each tier.</desc>",
        f'<rect width="1200" height="800" fill="{PAPER}"/>',
    ]

    def text(x, y, content, size=13, weight=400, anchor="start", fill=INK):
        parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{content}</text>'
        )

    ox, floor = 230, 745

    def px(y):
        return ox + y * S

    def pz(z):
        return floor - z * S

    def rect(y, z, w, h, fill, stroke=INK, extra=""):
        parts.append(
            f'<rect x="{px(y):.1f}" y="{pz(z + h):.1f}" width="{w * S:.1f}" height="{h * S:.1f}" rx="2" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.2"{extra}/>'
        )

    def line(points, stroke, width, extra=""):
        path = "M" + "L".join(f"{px(y):.1f} {pz(z):.1f}" for y, z in points)
        parts.append(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{extra}/>'
        )

    text(40, 44, "Tender reach at the prototype shelf", 24, 600)
    text(
        40,
        68,
        "Seen from behind the robot, which drives along the shelf and reaches out to its left. Sizes in millimetres.",
        14,
        fill=GREY,
    )
    parts.append(
        f'<path d="M{px(-0.5):.1f} {floor}H{px(0.95):.1f}" stroke="{INK}" stroke-width="1.5"/>'
    )

    # shelf
    for deck in DECKS:
        rect(SHELF_FRONT, deck - 0.012, SHELF_DEPTH, 0.012, FRAME)
    for y in (SHELF_FRONT, SHELF_FRONT + SHELF_DEPTH - 0.025):
        rect(y, 0, 0.025, 1.8, FRAME)
    tabs = {}
    for tier, deck in enumerate(DECKS[1:3]):
        for row, depth in enumerate(ROWS):
            centre = SHELF_FRONT + depth
            rect(centre - 0.05, deck + 0.05, 0.10, 0.05, "#ffffff")
            parts.append(
                f'<ellipse cx="{px(centre):.1f}" cy="{pz(deck + 0.16):.1f}" rx="19" ry="17" fill="{CROP}"/>'
            )
            tab = (centre - 0.045, deck + 0.135)
            tabs[tier, row] = tab
            line([(tab[0], deck + 0.10), tab], PRINTED, 3)

    # robot: base, wheels, column
    rect(-d.BASE_W / 2, d.GROUND_CLEARANCE, d.BASE_W, d.BASE_H, FRAME)
    for side in (-1, 1):
        rect(side * 0.2555 - 0.0225, 0, 0.045, d.WHEEL_D, DRIVE, DRIVE)
    column_foot = d.DECK_H + 0.026
    rect(-0.02, column_foot, 0.04, d.COLUMN_H, FRAME)

    # the band the level hand can reach, over the column's travel
    low = d.TENDER_ARM_MIN + SHOULDER - 0.05
    high = d.TENDER_ARM_MAX + SHOULDER + 0.05
    y0, y1 = d.TENDER_ARM_Y + FOLD_LIMIT, d.TENDER_ARM_Y + WORKING_REACH
    rect(y0, low, y1 - y0, high - low, REACH, REACH, ' fill-opacity="0.10" stroke-dasharray="7 5"')

    # carriage and arm at each tier
    for tier, opacity in ((0, 0.45), (1, 1.0)):
        tab = tabs[tier, 0]
        plate = tab[1] + 0.03 - SHOULDER
        parts.append(f'<g opacity="{opacity}">')
        rect(-0.05, plate - 0.12, 0.10, 0.13, PRINTED)
        rect(-0.05, plate - 0.026, d.TENDER_ARM_Y + 0.10, 0.02, FRAME)
        rect(d.TENDER_ARM_Y - 0.045, plate, 0.09, 0.05, PRINTED)
        shoulder = (d.TENDER_ARM_Y, plate + SHOULDER)
        wrist = (tab[0] - HAND, tab[1])
        # elbow above the line from shoulder to wrist
        dy, dz = wrist[0] - shoulder[0], wrist[1] - shoulder[1]
        dist = (dy * dy + dz * dz) ** 0.5
        along = (UPPER**2 - FORE**2 + dist**2) / (2 * dist)
        up = max(UPPER**2 - along**2, 0) ** 0.5
        elbow = (
            shoulder[0] + along * dy / dist - up * dz / dist,
            shoulder[1] + along * dz / dist + up * dy / dist,
        )
        line([shoulder, elbow, wrist, tab], PRINTED, 9)
        for joint in (shoulder, elbow, wrist):
            parts.append(
                f'<circle cx="{px(joint[0]):.1f}" cy="{pz(joint[1]):.1f}" r="8" fill="#e3e7ec" stroke="{INK}" stroke-width="1.2"/>'
            )
        parts.append("</g>")

    # verdicts beside each row
    for (_tier, row), tab in tabs.items():
        ok = row == 0
        colour, mark = (REACH, "reached") if ok else (MISS, "out of reach")
        parts.append(
            f'<circle cx="{px(tab[0]):.1f}" cy="{pz(tab[1]):.1f}" r="7" fill="none" stroke="{colour}" stroke-width="2.4"/>'
        )
        text(
            px(SHELF_FRONT + SHELF_DEPTH) + 14,
            pz(tab[1]) + (4 if ok else 22),
            f"{'near' if ok else 'far'} row: {mark}",
            12.5,
            600,
            fill=colour,
        )

    def dim(y1, y2, z, label):
        parts.append(
            f'<path d="M{px(y1):.1f} {pz(z):.1f}H{px(y2):.1f}" stroke="{GREY}" stroke-width="1"/>'
        )
        for y in (y1, y2):
            parts.append(f'<circle cx="{px(y):.1f}" cy="{pz(z):.1f}" r="2.4" fill="{GREY}"/>')
        text((px(y1) + px(y2)) / 2, pz(z) - 7, label, 12, anchor="middle", fill=GREY)

    dim(0, d.TENDER_ARM_Y, 1.63, f"{d.TENDER_ARM_Y * 1000:.0f}")
    dim(d.TENDER_ARM_Y, y1, 1.71, f"working reach {WORKING_REACH * 1000:.0f}")
    dim(HALF_WIDTH, SHELF_FRONT, 0.30, f"{GAP * 1000:.0f}")
    text(px(-0.02), pz(column_foot + d.COLUMN_H) - 10, "column", 12, anchor="middle", fill=GREY)
    text(
        px(SHELF_FRONT + SHELF_DEPTH / 2),
        pz(1.8) - 34,
        "prototype shelf",
        12,
        anchor="middle",
        fill=GREY,
    )

    notes = [
        ("What the drawing shows", INK, 600),
        ("The blue band is where the gripper can work with the hand level:", INK, 400),
        (
            f"from {FOLD_LIMIT * 1000:.0f} to {WORKING_REACH * 1000:.0f} mm out from the arm's axis, at any height the",
            INK,
            400,
        ),
        (
            f"column can bring the arm to ({(d.TENDER_ARM_MIN + SHOULDER) * 1000:.0f} to {(d.TENDER_ARM_MAX + SHOULDER) * 1000:.0f} mm for the shoulder).",
            INK,
            400,
        ),
        ("", INK, 400),
        ("The near row of both tiers is inside the band.", REACH, 600),
        ("The far row is not, and the near row's plants are in the way.", MISS, 600),
        ("", INK, 400),
        ("So with this arm the shelf needs an aisle on both sides, or", INK, 400),
        ("channels no further than about 150 mm in from its edge.", INK, 400),
        ("", INK, 400),
        ("The arm's link lengths are placeholders until the arm is built", INK, 400),
        ("and measured. Every figure here follows from them.", INK, 400),
    ]
    for i, (content, colour, weight) in enumerate(notes):
        text(730, 210 + i * 22, content, 14, weight, fill=colour)
    text(40, 786, "A proposal. Not built or tested.", 13, fill=GREY)

    OUT.mkdir(exist_ok=True)
    (OUT / "reach.svg").write_text("\n".join([*parts, "</svg>"]) + "\n")


if __name__ == "__main__":
    reach()
    print(f"wrote reach.svg to {OUT}")
