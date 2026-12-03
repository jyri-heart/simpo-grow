"""Generate the delivery rover drawing: `uv run python hardware/robots/delivery-rover/draw.py`."""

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
POWER = "#2f8f46"
BRAIN = "#2f7fd6"
LIMIT = "#c92a2a"
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'
S = 560  # pixels per metre

# The Finnish envelope for a light automated goods carrier; see robotics/rover rules.py.
MAX_L, MAX_W, MAX_H = 0.80, 0.65, 0.80
# Planning estimate with the rated load; see `uv run simpo-rover-sim --slopes`.
COM_X, COM_Z = 0.05, 0.25


def layout():
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" width="1200" height="800" '
        'role="img" aria-labelledby="t d">',
        '<title id="t">Delivery rover layout</title><desc id="d">Side and top views of the delivery '
        "rover inside the largest size the Finnish rules allow.</desc>",
        f'<rect width="1200" height="800" fill="{PAPER}"/>',
    ]

    def text(x, y, content, size=13, weight=400, anchor="start", fill=INK):
        parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}" paint-order="stroke" stroke="{PAPER}" stroke-width="4">'
            f"{content}</text>"
        )

    def view(ox, oy):
        """Drawing helpers for a view whose origin (rover centre, ground or centre line) is at ox, oy."""

        def rect(x, z, w, h, fill, stroke=INK, extra="", radius=2, width=1.3):
            parts.append(
                f'<rect x="{ox + x * S:.1f}" y="{oy - (z + h) * S:.1f}" width="{w * S:.1f}" '
                f'height="{h * S:.1f}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{extra}/>'
            )

        def circle(x, z, r, fill, stroke=INK):
            parts.append(
                f'<circle cx="{ox + x * S:.1f}" cy="{oy - z * S:.1f}" r="{r * S:.1f}" fill="{fill}" '
                f'stroke="{stroke}" stroke-width="1.3"/>'
            )

        def dim(x1, z1, x2, z2, label, above=True):
            parts.append(
                f'<path d="M{ox + x1 * S:.1f} {oy - z1 * S:.1f}L{ox + x2 * S:.1f} {oy - z2 * S:.1f}" '
                f'stroke="{GREY}" stroke-width="1"/>'
            )
            for x, z in ((x1, z1), (x2, z2)):
                parts.append(
                    f'<circle cx="{ox + x * S:.1f}" cy="{oy - z * S:.1f}" r="2.4" fill="{GREY}"/>'
                )
            if x1 == x2:
                text(ox + x1 * S + 8, oy - (z1 + z2) / 2 * S + 4, label, 12, fill=GREY)
            else:
                text(
                    ox + (x1 + x2) / 2 * S,
                    oy - z1 * S + (-7 if above else 16),
                    label,
                    12,
                    anchor="middle",
                    fill=GREY,
                )

        return rect, circle, dim

    text(40, 44, "Delivery rover: layout", 24, 600)
    text(
        40,
        68,
        "Side view and top view, front to the right. The red dashed outline is the largest size the Finnish rules allow. Sizes in millimetres.",
        14,
        fill=GREY,
    )

    half_l, low = d.ROVER_L / 2, d.ROVER_RAIL_Z
    deck = low + 0.03
    box_l, box_w, box_h = d.ROVER_BOX

    # ---- side view
    ox, oy = 330, 600
    rect, circle, dim = view(ox, oy)
    parts.append(f'<path d="M40 {oy}H640" stroke="{INK}" stroke-width="1.5"/>')
    rect(-MAX_L / 2, 0, MAX_L, MAX_H, "none", LIMIT, ' stroke-dasharray="8 5"')
    text(
        ox - MAX_L / 2 * S + 8,
        oy - MAX_H * S + 18,
        f"allowed: {MAX_L * 1000:.0f} long, {MAX_H * 1000:.0f} high",
        12,
        fill=LIMIT,
    )
    rect(-0.004, deck, 0.008, 0.52, FRAME, GREY)  # flag rod, cut short
    text(
        ox + 10,
        oy - (deck + 0.47) * S + 4,
        f"flag rod to {d.ROVER_FLAG_H * 1000:.0f}, not counted",
        12,
        fill=GREY,
    )
    rect(-0.33, low, 0.66, 0.23, "none", FRAME, width=7)
    rect(-box_l / 2, deck, box_l, box_h - 0.06, "#ffffff")
    rect(-box_l / 2, deck + box_h - 0.06, box_l, 0.06, "#ffffff")
    rect(-0.32, deck + box_h, 0.64, 0.02, FRAME)
    rect(0.30, deck + 0.21, 0.045, box_h - 0.19, PRINTED)  # latch
    rect(-0.34, deck + 0.21, 0.04, box_h - 0.19, PRINTED)  # hinge
    rect(0.08, 0.105, 0.22, 0.08, POWER)
    rect(-0.09, 0.125, 0.12, 0.06, BRAIN)
    rect(0.335, low + 0.15, 0.02, 0.11, BRAIN)
    for end in (-half_l, half_l - 0.03):
        rect(end, low - 0.01, 0.03, 0.05, DRIVE)
    circle(d.ROVER_DRIVE_X, d.ROVER_WHEEL_D / 2, d.ROVER_WHEEL_D / 2, DRIVE)
    circle(d.ROVER_DRIVE_X, d.ROVER_WHEEL_D / 2, 0.045, FRAME)
    rect(d.ROVER_DRIVE_X - 0.165, 0.15, 0.03, 0.05, PRINTED)  # brake shoe
    circle(d.ROVER_CASTER_X - 0.03, d.ROVER_CASTER_D / 2, d.ROVER_CASTER_D / 2, GREY)
    circle(COM_X, COM_Z, 0.014, PAPER)
    parts.append(
        f'<path d="M{ox + COM_X * S - 8:.1f} {oy - COM_Z * S:.1f}h16M{ox + COM_X * S:.1f} {oy - COM_Z * S - 8:.1f}v16" stroke="{INK}" stroke-width="1.3"/>'
    )
    text(ox + COM_X * S + 14, oy - COM_Z * S - 8, "centre of mass, loaded", 12, fill=GREY)
    dim(-half_l, -0.05, half_l, -0.05, f"{d.ROVER_L * 1000:.0f}", above=False)
    dim(
        d.ROVER_CASTER_X,
        -0.11,
        d.ROVER_DRIVE_X,
        -0.11,
        f"wheelbase {(d.ROVER_DRIVE_X - d.ROVER_CASTER_X) * 1000:.0f}",
        above=False,
    )
    dim(0.47, 0, 0.47, d.ROVER_H, f"{d.ROVER_H * 1000:.0f}")
    dim(-0.47, 0, -0.47, 0.105, "")
    text(ox - 0.47 * S - 8, oy - 0.0525 * S + 4, "105 clear", 12, anchor="end", fill=GREY)

    # ---- top view
    ox, oy = 905, 400
    rect, circle, dim = view(ox, oy)
    rect(-MAX_L / 2, -MAX_W / 2, MAX_L, MAX_W, "none", LIMIT, ' stroke-dasharray="8 5"')
    text(
        ox - MAX_L / 2 * S + 8,
        oy - MAX_W / 2 * S + 18,
        f"allowed: {MAX_W * 1000:.0f} wide",
        12,
        fill=LIMIT,
    )
    rect(-0.33, -0.23, 0.66, 0.46, "none", FRAME, width=7)
    rect(-box_l / 2, -box_w / 2, box_l, box_w, "#ffffff")
    for y in (-0.15, 0.13):
        rect(-0.32, y, 0.64, 0.02, FRAME)
    for side in (-1, 1):
        rect(
            d.ROVER_DRIVE_X - d.ROVER_WHEEL_D / 2,
            side * 0.28 - 0.0325,
            d.ROVER_WHEEL_D,
            0.065,
            DRIVE,
            DRIVE,
            radius=6,
        )
        rect(d.ROVER_DRIVE_X - 0.165, side * 0.28 - 0.03, 0.03, 0.06, PRINTED)
        rect(
            d.ROVER_CASTER_X - 0.03 - d.ROVER_CASTER_D / 2,
            side * 0.19 - 0.0225,
            d.ROVER_CASTER_D,
            0.045,
            GREY,
            GREY,
            radius=5,
        )
    for end in (-half_l, half_l - 0.03):
        rect(end, -0.23, 0.03, 0.46, DRIVE)
    rect(0.30, -0.045, 0.045, 0.09, PRINTED)
    rect(0.335, 0.09, 0.02, 0.08, BRAIN)
    text(ox, oy + 4, "insulated box", 13, anchor="middle", fill=GREY)
    text(
        ox,
        oy + 22,
        f"{box_l * 1000:.0f} × {box_w * 1000:.0f} × {box_h * 1000:.0f}",
        12,
        anchor="middle",
        fill=GREY,
    )
    dim(-half_l, -0.37, half_l, -0.37, f"{d.ROVER_L * 1000:.0f}", above=False)
    dim(0.455, -d.ROVER_W / 2, 0.455, d.ROVER_W / 2, f"{d.ROVER_W * 1000:.0f}")
    text(
        ox + d.ROVER_DRIVE_X * S,
        oy - 0.335 * S,
        "driven wheels, with brakes",
        12,
        anchor="middle",
        fill=GREY,
    )
    text(
        ox + (d.ROVER_CASTER_X - 0.03) * S,
        oy - 0.245 * S,
        "casters",
        12,
        anchor="middle",
        fill=GREY,
    )

    text(
        40,
        786,
        "A proposal. Not built or tested. The limits are from the transport agency's summary, read on 3 December 2026; check the current rules.",
        13,
        fill=GREY,
    )
    OUT.mkdir(exist_ok=True)
    (OUT / "layout.svg").write_text("\n".join([*parts, "</svg>"]) + "\n")


if __name__ == "__main__":
    layout()
    print(f"wrote layout.svg to {OUT}")
