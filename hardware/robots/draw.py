"""Generate the robot family drawing: `uv run python hardware/robots/draw.py`.

Dimensions come from dimensions.py, in metres. Output goes to `images/` next to this file.
"""

from pathlib import Path

import dimensions as d

OUT = Path(__file__).parent / "images"

INK = "#1f2733"
GREY = "#5b6474"
MUTED = "#b9bfc8"
PAPER = "#fbfaf7"
DRIVE = "#2a3346"  # drive module
POWER = "#2b8a3e"  # battery module
BRAIN = "#2f7fd6"  # compute and sensing module
TOOL = "#f0b429"  # tool interface
PRINTED = "#e8590c"  # printed structure specific to one robot
BODY = "#e3e7ec"
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'
S = 150  # pixels per metre
FLOOR = 560


class Canvas:
    def __init__(self, width, height, title, desc):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
            f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        ]

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, content, size=13, weight=400, anchor="start", fill=INK):
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{content}</text>'
        )

    def box(self, x, z, w, h, fill, radius=3, stroke=INK):
        """A rectangle given in metres, with x from the robot's origin and z up from the floor."""
        self.add(
            f'<rect x="{x * S:.1f}" y="{FLOOR - (z + h) * S:.1f}" width="{w * S:.1f}" '
            f'height="{h * S:.1f}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
        )

    def wheel(self, x, diameter, fill=INK):
        r = diameter / 2 * S
        self.add(f'<circle cx="{x * S:.1f}" cy="{FLOOR - r:.1f}" r="{r:.1f}" fill="{fill}"/>')
        self.add(
            f'<circle cx="{x * S:.1f}" cy="{FLOOR - r:.1f}" r="{r * 0.35:.1f}" fill="{MUTED}"/>'
        )

    def line(self, points, stroke, width):
        path = "M" + "L".join(f"{x * S:.1f} {FLOOR - z * S:.1f}" for x, z in points)
        self.add(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            'stroke-linejoin="round" stroke-linecap="round"/>'
        )

    def joint(self, x, z, r=0.035):
        self.add(
            f'<circle cx="{x * S:.1f}" cy="{FLOOR - z * S:.1f}" r="{r * S:.1f}" fill="{BODY}" '
            f'stroke="{INK}" stroke-width="1.3"/>'
        )

    def group(self, x_px, draw):
        self.add(f'<g transform="translate({x_px} 0)">')
        draw(self)
        self.add("</g>")

    def save(self, name):
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text("\n".join([*self.parts, "</svg>"]) + "\n")


def base(c, caster=True):
    """The shared drive base: two driven wheels, a caster, battery, computer and tool interface."""
    c.wheel(0.14, d.WHEEL_D)
    if caster:
        c.wheel(d.BASE_L - 0.07, d.CASTER_D, GREY)
    c.box(0, d.GROUND_CLEARANCE, d.BASE_L, d.BASE_H, DRIVE, 6)
    c.box(0.22, d.GROUND_CLEARANCE + 0.03, 0.2, 0.11, POWER)
    c.box(0.45, d.GROUND_CLEARANCE + 0.04, 0.11, 0.09, BRAIN)
    c.box(d.BASE_L - 0.05, d.DECK_H - 0.04, 0.07, 0.06, BRAIN, 2)  # lidar
    c.box(0.18, d.DECK_H, 0.24, 0.025, TOOL, 2)  # tool interface


def carrier(c):
    base(c)
    c.box(0.03, d.DECK_H + 0.025, 0.54, 0.03, PRINTED, 2)
    c.box(0.08, d.DECK_H + 0.055, 0.44, 0.08, "#ffffff", 2)  # a tray
    for i in range(5):
        cx = (0.13 + i * 0.085) * S
        c.add(
            f'<ellipse cx="{cx:.1f}" cy="{FLOOR - (d.DECK_H + 0.17) * S:.1f}" rx="7" ry="6" fill="#3f9142"/>'
        )


def tender(c):
    base(c)
    top = d.DECK_H + 0.025
    c.box(0.265, top, 0.03, d.COLUMN_H, MUTED, 1)  # lift column
    c.box(0.20, top, 0.06, 0.15, DRIVE, 2)  # lift motor
    plate = 0.78  # height of the plate the arm stands on
    c.box(0.245, plate - 0.12, 0.07, 0.13, PRINTED, 2)  # carriage
    c.box(0.13, plate - 0.02, 0.42, 0.02, MUTED, 1)  # rack spokes
    for x in (0.14, 0.52):  # carried pots
        c.box(x - 0.03, plate - 0.03, 0.06, 0.075, PRINTED, 2)
        c.add(
            f'<ellipse cx="{x * S:.1f}" cy="{FLOOR - (plate + 0.09) * S:.1f}" rx="7" ry="6" fill="#3f9142"/>'
        )
    shoulder = (0.31, plate + d.SMALL_ARM[0])
    elbow = (shoulder[0] + 0.02, shoulder[1] + d.SMALL_ARM[1])
    wrist = (elbow[0] + 0.10, elbow[1] - 0.09)
    c.box(0.28, plate, 0.06, 0.05, PRINTED, 2)
    c.line([shoulder, elbow, wrist], PRINTED, 7)
    for point in (shoulder, elbow, wrist):
        c.joint(*point, r=0.022)
    c.line([wrist, (wrist[0] + 0.07, wrist[1] - 0.02)], INK, 3)


def lifter(c):
    base(c, caster=False)
    low = d.GROUND_CLEARANCE
    c.line([(d.BASE_L + 0.05, 0.95), (0.015, d.DECK_H)], MUTED, 5)  # brace
    c.box(d.BASE_L - 0.03, low - 0.03, d.LEG_L + 0.03, 0.03, MUTED, 1)  # leg under the load
    c.wheel(d.BASE_L + d.LEG_L - 0.03, d.LEG_CASTER_D, GREY)
    c.box(d.BASE_L + 0.03, low, 0.04, d.MAST_H, MUTED, 1)  # mast
    c.box(d.BASE_L + 0.015, low + 0.03, 0.07, 0.16, DRIVE, 2)  # lift motor, kept low
    fork_z = 1.03
    c.box(d.BASE_L + 0.005, fork_z - 0.02, 0.125, 0.215, PRINTED, 2)  # carriage
    c.box(d.BASE_L + 0.005, fork_z - 0.02, d.FORK_L, 0.02, MUTED, 1)
    c.box(d.BASE_L + 0.12, fork_z, d.LIFTER_TRAY_L, 0.06, "#ffffff", 2)  # a tray on the forks
    for i in range(6):
        cx = (d.BASE_L + 0.165 + i * 0.082) * S
        c.add(
            f'<ellipse cx="{cx:.1f}" cy="{FLOOR - (fork_z + 0.095) * S:.1f}" rx="7" ry="6" fill="#3f9142"/>'
        )


def trolley(c):
    rise = d.RAIL_RISE  # it is drawn standing on the pipe rail
    pipe_top = d.PIPE_H + d.PIPE_D / 2
    c.box(-0.12, pipe_top - d.PIPE_D, d.TROLLEY_L + 0.24, d.PIPE_D, "#d9480f", 3, "#d9480f")
    mid = d.TROLLEY_L / 2
    axle, roller = mid + d.TROLLEY_AXLE_X, mid + d.TROLLEY_ROLLER_X
    low, deck = d.GROUND_CLEARANCE + rise, d.DECK_H + rise
    c.box(0, low, d.TROLLEY_L, d.BASE_H, MUTED, 3)
    c.box(0.16, low + 0.02, 0.26, 0.11, POWER)
    c.box(0.9, low + 0.03, 0.1, 0.07, BRAIN)
    for x, diameter, fill in (
        (axle, d.WHEEL_D, INK),
        (axle, d.RAIL_DRUM_D, PRINTED),
        (roller, d.RAIL_ROLLER_D, PRINTED),
    ):
        r = diameter / 2 * S
        z = pipe_top + d.RAIL_DRUM_D / 2 if diameter != d.RAIL_ROLLER_D else pipe_top + diameter / 2
        c.add(f'<circle cx="{x * S:.1f}" cy="{FLOOR - z * S:.1f}" r="{r:.1f}" fill="{fill}"/>')
    for end in (0.03, d.TROLLEY_L - 0.03):
        c.line([(end, deck), (mid, deck + 1.07)], MUTED, 4)  # braces
    c.box(mid - 0.02, deck, 0.04, d.TROLLEY_MAST_H, MUTED, 1)  # mast
    c.box(mid - 0.06, deck + 0.02, 0.07, 0.16, DRIVE, 2)  # lift motor, kept low
    plate = 1.75 + rise
    c.box(mid - 0.035, plate - 0.2, 0.125, 0.215, PRINTED, 2)  # carriage
    c.box(mid + 0.085, plate - 0.012, 0.18, 0.012, TOOL, 1)
    c.box(mid + 0.165, plate, 0.02, 0.15, MUTED, 1)
    c.box(mid + 0.15, plate + 0.15, 0.05, 0.05, BRAIN, 2)  # cameras, one facing each row


def rover(c):
    mid = d.ROVER_L / 2
    low, deck = d.ROVER_RAIL_Z, d.ROVER_RAIL_Z + 0.03
    c.box(mid - 0.01, deck, 0.02, d.ROVER_FLAG_H - deck, MUTED, 1)
    c.box(0.03, low, 0.66, 0.23, MUTED, 3)  # frame
    c.box(0.06, deck, d.ROVER_BOX[0], d.ROVER_BOX[2], "#ffffff", 6)  # insulated box
    c.box(0.04, deck + d.ROVER_BOX[2], 0.64, 0.02, PRINTED, 2)  # lid frame and latch
    c.box(mid + 0.08, 0.105, 0.22, 0.08, POWER)
    c.box(mid - 0.09, 0.125, 0.12, 0.06, BRAIN)
    c.box(d.ROVER_L - 0.03, low + 0.15, 0.03, 0.1, BRAIN, 2)  # keypad and camera
    c.box(0, low - 0.01, 0.03, 0.05, DRIVE, 2)
    c.box(d.ROVER_L - 0.03, low - 0.01, 0.03, 0.05, DRIVE, 2)
    c.wheel(mid + d.ROVER_DRIVE_X, d.ROVER_WHEEL_D)
    c.wheel(mid + d.ROVER_CASTER_X - 0.03, d.ROVER_CASTER_D, GREY)
    c.box(mid - 0.01, d.ROVER_FLAG_H - 0.09, 0.12, 0.08, PRINTED, 1)  # flag


def person(c):
    h = 1.8
    c.add(f'<circle cx="0" cy="{FLOOR - (h - 0.13) * S:.1f}" r="{0.13 * S:.1f}" fill="{MUTED}"/>')
    c.line([(0, h - 0.3), (0, 0.8)], MUTED, 0.2 * S)
    c.line([(-0.04, 0.8), (-0.12, 0)], MUTED, 0.11 * S)
    c.line([(0.04, 0.8), (0.12, 0)], MUTED, 0.11 * S)


ROBOTS = [
    ("Carrier", "moves trays and crates", carrier, 60, d.BASE_L),
    ("Tender", "plants, harvests, assembles", tender, 260, d.BASE_L),
    ("Lifter", "reaches trays up to 1.6 m", lifter, 450, d.BASE_L + d.LEG_L),
    ("Rail trolley", "photographs tall crops from the pipe rails", trolley, 690, d.TROLLEY_L),
    ("Delivery rover", "takes meals to homes, outdoors", rover, 950, d.ROVER_L),
]


def family():
    c = Canvas(
        1200,
        780,
        "Robot family",
        "Side views of five robot types built from shared modules, with a person for scale.",
    )
    c.text(40, 44, "Robot family: five robots from shared modules", 24, 600)
    c.text(
        40,
        68,
        "Carrier and Tender share one drive base; the Lifter adds legs and a mast, and the rail trolley borrows that mast. A rough concept, not a design.",
        14,
        fill=GREY,
    )
    c.add(f'<path d="M30 {FLOOR}H1170" stroke="{INK}" stroke-width="1.6"/>')
    c.group(1130, person)
    c.text(1130, FLOOR - 1.8 * S - 12, "1.8 m", 12, 600, "middle", GREY)
    for name, role, draw, x, width in ROBOTS:
        c.group(x, draw)
        mid = x + width * S / 2
        c.text(mid, FLOOR + 30, name, 15, 600, "middle")
        c.text(mid, FLOOR + 50, role, 11.5, 400, "middle", GREY)
    legend = [
        (DRIVE, "Drive module", "wheels, motors, motor controller"),
        (POWER, "Power module", "battery, charging contacts"),
        (BRAIN, "Brain and senses", "computer, lidar, cameras"),
        (TOOL, "Tool interface", "one mount and plug for every tool"),
        (PRINTED, "Printed structure", "the parts specific to each robot"),
    ]
    c.add(f'<path d="M40 {FLOOR + 80}H1160" stroke="{MUTED}"/>')
    for i, (colour, title, detail) in enumerate(legend):
        x = 40 + i * 226
        c.add(f'<rect x="{x}" y="{FLOOR + 104}" width="16" height="16" rx="3" fill="{colour}"/>')
        c.text(x + 24, FLOOR + 117, title, 13.5, 600)
        c.text(x + 24, FLOOR + 135, detail, 11.5, fill=GREY)
    c.text(
        40,
        FLOOR + 180,
        "Printed: brackets, housings, arm links, wheel hubs, gripper fingers.   Bought: motors, batteries, electronics, sensors, bearings, aluminium profiles.",
        12.5,
        fill=GREY,
    )
    c.save("family.svg")


if __name__ == "__main__":
    family()
    print(f"wrote family.svg to {OUT}")
