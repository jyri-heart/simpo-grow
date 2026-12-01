"""Generate the prototype shelf drawings: `uv run python hardware/prototype-shelf/draw.py`.

All dimensions are in centimetres and defined once below, so the drawings stay in step with
the design. Output goes to the `images/` directory next to this file.
"""

from pathlib import Path

OUT = Path(__file__).parent / "images"

# ---- design dimensions (cm)
SHELF_W, SHELF_D = 90, 45
DECKS = {"bottom": 10, "tier1": 70, "tier2": 120, "top": 170}
POST_TOP = 180
CHANNEL_LEN, CHANNEL_W, CHANNEL_H = 100, 10, 5
CHANNEL_DROP = 2.5  # fall over the channel length, about 1:40
CHANNEL_LIFT = 6  # height of the high end above its deck
RES_W, RES_D, RES_H = 60, 40, 32
ENVELOPE_W, ENVELOPE_D, ENVELOPE_H = 110, 50, 200
AISLE = 80
SITES = 6

# ---- palette
INK = "#1f2733"
MUTED = "#b9bfc8"
MUTED_FILL = "#eef0f3"
PAPER = "#fbfaf7"
STEEL = "#8a94a3"
WATER = "#2f7fd6"
WATER_FILL = "#d6e8fb"
PLANT = "#3f9142"
LIGHT = "#f0b429"
BOX = "#dfe5ee"
ACCENT = "#d9480f"
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'


class Canvas:
    def __init__(self, width, height, title, desc):
        self.width, self.height = width, height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
            "<defs>"
            f'<marker id="flow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" '
            f'markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" '
            f'fill="{WATER}"/></marker>'
            f'<marker id="dim" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
            f'markerHeight="7" orient="auto-start-reverse"><path d="M0 1L9 5L0 9" fill="none" '
            f'stroke="{INK}" stroke-width="1.2"/></marker>'
            "</defs>",
            f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        ]

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, content, size=13, weight=400, anchor="start", fill=INK):
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{content}</text>'
        )

    def save(self, name):
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text("\n".join([*self.parts, "</svg>"]) + "\n")


class View:
    """Maps design centimetres to drawing pixels for one elevation or plan."""

    def __init__(self, canvas, left, bottom, scale, stage=None):
        self.c, self.left, self.bottom, self.s = canvas, left, bottom, scale
        self.stage = stage  # when set, earlier build stages are drawn muted

    def x(self, cm):
        return self.left + cm * self.s

    def y(self, cm):
        return self.bottom - cm * self.s

    def tone(self, stage, stroke, fill):
        """Colours for a part: full for the current stage, muted for earlier ones."""
        if self.stage is None or stage == self.stage:
            return stroke, fill
        return MUTED, MUTED_FILL

    def shown(self, stage):
        return self.stage is None or stage <= self.stage

    def rect(self, x, z, w, h, stroke, fill, extra="", width=1.4, radius=0):
        self.c.add(
            f'<rect x="{self.x(x):.1f}" y="{self.y(z + h):.1f}" width="{w * self.s:.1f}" '
            f'height="{h * self.s:.1f}" rx="{radius}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width}" {extra}/>'
        )

    def poly(self, points, stroke, fill, width=1.4):
        coords = " ".join(f"{self.x(px):.1f},{self.y(pz):.1f}" for px, pz in points)
        self.c.add(
            f'<polygon points="{coords}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width}" stroke-linejoin="round"/>'
        )

    def line(self, points, stroke, width=1.4, extra=""):
        d = "M" + "L".join(f"{self.x(px):.1f} {self.y(pz):.1f}" for px, pz in points)
        self.c.add(
            f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>'
        )

    def pipe(self, points, stage, width, arrows=True):
        stroke, _ = self.tone(stage, WATER, WATER_FILL)
        self.line(points, stroke, width * self.s)
        if arrows and stroke == WATER and self.s >= 2.4:
            for (x1, z1), (x2, z2) in zip(points, points[1:], strict=False):
                if abs(x2 - x1) + abs(z2 - z1) < 18:
                    continue
                mx, mz = (x1 + x2) / 2, (z1 + z2) / 2
                dx, dz = (x2 - x1) * 0.02, (z2 - z1) * 0.02
                self.line(
                    [(mx - dx, mz - dz), (mx + dx, mz + dz)],
                    "none",
                    3,
                    'marker-end="url(#flow)"',
                )

    def callout(self, number, x, z, to_x, to_z):
        """A numbered marker at (to_x, to_z) with a leader to the part at (x, z)."""
        self.line([(x, z), (to_x, to_z)], INK, 0.8)
        cx, cy = self.x(to_x), self.y(to_z)
        self.c.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="{INK}"/>')
        self.c.text(cx, cy + 4.2, str(number), 12, 700, "middle", "#fff")

    def dim_h(self, x1, x2, z, label, below=True):
        y = self.y(z)
        self.c.add(
            f'<path d="M{self.x(x1):.1f} {y:.1f}H{self.x(x2):.1f}" stroke="{INK}" '
            f'stroke-width="1" marker-start="url(#dim)" marker-end="url(#dim)"/>'
        )
        self.c.text(
            (self.x(x1) + self.x(x2)) / 2, y + (16 if below else -7), label, 12, 600, "middle"
        )

    def dim_v(self, x, z1, z2, label):
        px = self.x(x)
        self.c.add(
            f'<path d="M{px:.1f} {self.y(z1):.1f}V{self.y(z2):.1f}" stroke="{INK}" '
            f'stroke-width="1" marker-start="url(#dim)" marker-end="url(#dim)"/>'
        )
        mid = (self.y(z1) + self.y(z2)) / 2
        self.c.add(
            f'<text transform="translate({px - 7:.1f} {mid:.1f}) rotate(-90)" {FONT} '
            f'font-size="12" font-weight="600" text-anchor="middle" fill="{INK}">{label}</text>'
        )


def channel_z(tier, x):
    """Height of the channel floor at position x along the shelf."""
    high = DECKS[tier] + CHANNEL_LIFT
    return high - CHANNEL_DROP * (x + 5) / CHANNEL_LEN


def draw_front(v):
    """Front elevation. Parts are tagged with the build stage that adds them."""
    floor = (
        f'<path d="M{v.x(-22):.1f} {v.y(0):.1f}H{v.x(112):.1f}" stroke="{INK}" stroke-width="1.6"/>'
    )
    v.c.add(floor)

    # Stage 1: frame
    stroke, fill = v.tone(1, STEEL, "#e3e7ec")
    for post_x in (0, SHELF_W - 3):
        v.rect(post_x, 0, 3, POST_TOP, stroke, fill)
    for z in DECKS.values():
        v.rect(0, z - 2, SHELF_W, 2, stroke, fill)

    # Stage 2: reservoir, pump and its sensors
    if v.shown(2):
        stroke, fill = v.tone(2, INK, WATER_FILL)
        res_x = (SHELF_W - RES_W) / 2
        v.rect(res_x, DECKS["bottom"], RES_W, RES_H, stroke, "#fff", radius=3)
        v.rect(res_x + 0.8, DECKS["bottom"] + 0.8, RES_W - 1.6, RES_H * 0.68, "none", fill)
        v.rect(res_x - 1.5, DECKS["bottom"] + RES_H, RES_W + 3, 2.2, stroke, v.tone(2, INK, BOX)[1])
        stroke, fill = v.tone(2, INK, "#7d8896")
        v.rect(res_x + 4, DECKS["bottom"] + 1.5, 9, 7, stroke, fill, radius=2)  # pump
        lid = DECKS["bottom"] + RES_H + 2.2
        for probe_x in (38, 43, 48):  # pH, EC, water temperature
            v.rect(probe_x, lid - 20, 1.6, 23, stroke, v.tone(2, INK, "#c9ced6")[1])
        v.rect(55, lid - 3, 6, 5, stroke, v.tone(2, INK, "#c9ced6")[1], radius=1)  # level sensor
        v.rect(res_x + RES_W - 7, DECKS["bottom"] + 6, 6, 2, stroke, v.tone(2, INK, ACCENT)[1])

    # Stage 3: channels
    if v.shown(3):
        stroke, fill = v.tone(3, INK, "#ffffff")
        for tier in ("tier1", "tier2"):
            z_left, z_right = channel_z(tier, -5), channel_z(tier, 95)
            v.poly(
                [(-5, z_left), (95, z_right), (95, z_right + CHANNEL_H), (-5, z_left + CHANNEL_H)],
                stroke,
                fill,
            )
            for shim_x, shim_h in ((8, CHANNEL_LIFT - 0.4), (80, CHANNEL_LIFT - 2.4)):
                v.rect(shim_x, DECKS[tier], 4, shim_h, stroke, v.tone(3, INK, BOX)[1], width=1)

    # Stage 4: riser and feed lines
    if v.shown(4):
        res_x = (SHELF_W - RES_W) / 2
        top = channel_z("tier2", -5) + CHANNEL_H + 6
        v.pipe([(res_x + 8, DECKS["bottom"] + 8), (res_x + 8, 50), (-10, 50), (-10, top)], 4, 1.3)
        for tier in ("tier1", "tier2"):
            feed_z = channel_z(tier, -5) + CHANNEL_H + 5
            v.pipe([(-10, feed_z), (-1, feed_z), (-1, feed_z - 4)], 4, 0.7, arrows=False)
            stroke, fill = v.tone(4, INK, ACCENT)
            v.rect(-7.5, feed_z - 1.5, 3, 3, stroke, fill, width=1)  # valve

    # Stage 5: return pipe
    if v.shown(5):
        lid = DECKS["bottom"] + RES_H + 2.2
        v.pipe([(99, channel_z("tier2", 95) + 1), (99, 52), (68, 47), (68, lid - 2)], 5, 3)
        for tier in ("tier1", "tier2"):
            z = channel_z(tier, 95) + 1
            v.pipe([(93, z + 1), (99, z)], 5, 1.6, arrows=False)

    # Stage 6: lights, fans, electronics, air sensor and plants
    if v.shown(6):
        for under in ("tier2", "top"):
            stroke, fill = v.tone(6, INK, LIGHT)
            v.rect(6, DECKS[under] - 5, SHELF_W - 12, 2.4, stroke, fill, radius=1)
            if fill == LIGHT:
                glow = [
                    (8, DECKS[under] - 5),
                    (82, DECKS[under] - 5),
                    (90, DECKS[under] - 30),
                    (0, DECKS[under] - 30),
                ]
                coords = " ".join(f"{v.x(px):.1f},{v.y(pz):.1f}" for px, pz in glow)
                v.c.add(f'<polygon points="{coords}" fill="{LIGHT}" opacity="0.12"/>')
        stroke, fill = v.tone(6, INK, BOX)
        for tier in ("tier1", "tier2"):
            v.rect(77, DECKS[tier] + 26, 9, 9, stroke, fill, radius=1.5)
            cx, cy = v.x(81.5), v.y(DECKS[tier] + 30.5)
            v.c.add(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{3.3 * v.s:.1f}" fill="none" stroke="{stroke}"/>'
            )
        v.rect(8, DECKS["top"], 30, 13, stroke, fill, radius=2)  # electronics enclosure
        v.rect(50, DECKS["top"], 30, 9, stroke, v.tone(6, INK, "#c9ced6")[1], radius=1)  # PSU
        v.rect(3.5, DECKS["tier2"] + 24, 3, 4, stroke, v.tone(6, INK, ACCENT)[1], width=1)  # air
        stroke, fill = v.tone(6, PLANT, PLANT)
        for tier in ("tier1", "tier2"):
            for i in range(SITES):
                px = 5 + i * (CHANNEL_LEN - 20) / (SITES - 1)
                top = channel_z(tier, px) + CHANNEL_H
                for dx, dz, r in ((0, 5, 4.2), (-3.2, 3, 3), (3.2, 3, 3)):
                    v.c.add(
                        f'<ellipse cx="{v.x(px + dx):.1f}" cy="{v.y(top + dz):.1f}" '
                        f'rx="{r * v.s:.1f}" ry="{r * 0.8 * v.s:.1f}" fill="{fill}" '
                        f'opacity="{0.9 if fill == PLANT else 1}"/>'
                    )


def draw_side(v):
    """Side elevation: two channels per tier across the depth of the shelf."""
    v.c.add(
        f'<path d="M{v.x(-10):.1f} {v.y(0):.1f}H{v.x(SHELF_D + 10):.1f}" stroke="{INK}" stroke-width="1.6"/>'
    )
    for post_y in (0, SHELF_D - 3):
        v.rect(post_y, 0, 3, POST_TOP, STEEL, "#e3e7ec")
    for z in DECKS.values():
        v.rect(0, z - 2, SHELF_D, 2, STEEL, "#e3e7ec")
    res_y = (SHELF_D - RES_D) / 2
    v.rect(res_y, DECKS["bottom"], RES_D, RES_H, INK, "#fff", radius=3)
    v.rect(res_y + 0.8, DECKS["bottom"] + 0.8, RES_D - 1.6, RES_H * 0.68, "none", WATER_FILL)
    v.rect(res_y - 1.5, DECKS["bottom"] + RES_H, RES_D + 3, 2.2, INK, BOX)
    for tier, under in (("tier1", "tier2"), ("tier2", "top")):
        for row_y in (8, SHELF_D - 8 - CHANNEL_W):
            z = DECKS[tier] + CHANNEL_LIFT - 1
            v.rect(row_y, z, CHANNEL_W, CHANNEL_H, INK, "#fff", radius=1)
            for dx, dz, r in ((5, 10, 4.5), (1.5, 8, 3.2), (8.5, 8, 3.2)):
                v.c.add(
                    f'<ellipse cx="{v.x(row_y + dx):.1f}" cy="{v.y(z + dz):.1f}" '
                    f'rx="{r * v.s:.1f}" ry="{r * 0.8 * v.s:.1f}" fill="{PLANT}" opacity="0.9"/>'
                )
            v.rect(row_y + 2, DECKS[under] - 5, CHANNEL_W - 4, 2.4, INK, LIGHT, radius=1)
    v.rect(6, DECKS["top"], 22, 13, INK, BOX, radius=2)


def overview():
    c = Canvas(
        1200,
        830,
        "Prototype shelf overview",
        "Front and side views of the prototype shelf with numbered parts and main dimensions.",
    )
    c.text(40, 44, "Prototype shelf", 24, 600)
    c.text(
        40,
        68,
        "One self-contained module: 24 plants on two tiers over a nutrient reservoir",
        14,
        400,
        fill="#5b6474",
    )

    front = View(c, 175, 730, 3.1)
    c.text(front.x(45), 110, "FRONT", 12, 700, "middle", "#5b6474")
    draw_front(front)
    front.dim_h(0, SHELF_W, -9, f"shelf {SHELF_W} cm")
    front.dim_h(-12, 101, -18, f"with pipes {ENVELOPE_W} cm")
    front.dim_v(-44, 0, DECKS["top"] + 13, "about 185 cm")

    callouts = [
        (1, 62, 26, 62, 26, "Reservoir, 40 to 50 L, opaque, with lid"),
        (2, 23, 15, 6, 28, "Pump, 12 V"),
        (3, -10, 100, -30, 100, "Riser hose, 13 mm"),
        (4, -6, channel_z("tier2", -5) + 10, -30, 142, "Feed line and valve, one per channel"),
        (
            5,
            45,
            channel_z("tier2", 45) + 2.5,
            45,
            152,
            "NFT channels, two per tier, sloping 2.5 cm",
        ),
        (6, 99, 95, 116, 95, "Return pipe, 32 to 40 mm"),
        (7, 60, DECKS["tier2"] - 4, 60, 100, "LED bars, 24 V, two per tier"),
        (8, 86, DECKS["tier1"] + 30, 116, 108, "Fans, 12 V"),
        (9, 20, 177, 20, 195, "Electronics enclosure: ESP32, switches, converters"),
        (10, 68, 175, 68, 195, "Power supply, 24 V"),
        (11, 43, 48, 28, 62, "pH, EC and water temperature probes"),
        (12, 58, 44, 68, 62, "Level sensor in the lid"),
        (13, 71, 17, 116, 22, "Float switch: stops the pump if water is low"),
        (14, 5, 146, -30, 160, "Air temperature and humidity sensor"),
    ]
    for number, x, z, to_x, to_z, _ in callouts:
        front.callout(number, x, z, to_x, to_z)

    side = View(c, 625, 730, 3.1)
    c.text(side.x(SHELF_D / 2), 110, "SIDE", 12, 700, "middle", "#5b6474")
    draw_side(side)
    side.dim_h(0, SHELF_D, -9, f"{SHELF_D} cm")
    side.dim_v(-8, DECKS["tier1"], DECKS["tier2"], "50 cm per tier")

    c.text(830, 150, "Parts", 16, 600)
    for i, (number, *_, label) in enumerate(callouts):
        y = 182 + i * 30
        c.add(f'<circle cx="842" cy="{y - 4}" r="10" fill="{INK}"/>')
        c.text(842, y, str(number), 12, 700, "middle", "#fff")
        c.text(862, y, label, 13)
    c.add(f'<path d="M832 618H1160" stroke="{MUTED}"/>')
    c.add(
        f'<path d="M838 646H868" stroke="{WATER}" stroke-width="4" stroke-linecap="round" marker-end="url(#flow)"/>'
    )
    c.text(884, 650, "Water: pumped up on the left,", 13)
    c.text(884, 668, "back down by gravity on the right", 13)
    c.text(832, 706, "A proposal. Not built or tested yet.", 13, 600, fill=ACCENT)
    c.save("overview.svg")


def space():
    c = Canvas(
        1200,
        620,
        "Space needed by one module",
        "Floor plan of two facing rows of modules sharing an aisle, with the floor area per module.",
    )
    c.text(40, 44, "Space per module", 24, 600)
    c.text(
        40,
        68,
        "Modules stand side by side in rows. Two rows face each other across a shared aisle.",
        14,
        fill="#5b6474",
    )

    v = View(c, 90, 520, 1.55)
    rows = [(0, "back"), (ENVELOPE_D + AISLE, "front")]
    for row_z, _ in rows:
        for i in range(3):
            x = i * ENVELOPE_W
            first = i == 0 and row_z == 0
            v.rect(x, row_z, ENVELOPE_W, ENVELOPE_D, INK, "#ffffff", width=1.2)
            shelf_x, shelf_z = x + 12, row_z + (ENVELOPE_D - SHELF_D) / 2
            v.rect(shelf_x, shelf_z, SHELF_W, SHELF_D, STEEL, "#e9f3ea" if not first else "#cfe8d1")
            for row in (8, SHELF_D - 8 - CHANNEL_W):
                v.rect(x + 7, shelf_z + row, CHANNEL_LEN, CHANNEL_W, INK, "#fff", width=1)
                for k in range(SITES):
                    px = x + 17 + k * 16
                    v.c.add(
                        f'<circle cx="{v.x(px):.1f}" cy="{v.y(shelf_z + row + 5):.1f}" r="4.5" fill="{PLANT}" opacity="{1 if first else 0.55}"/>'
                    )
    v.rect(0, ENVELOPE_D, 3 * ENVELOPE_W, AISLE, "none", "#f1ede4")
    c.text(
        v.x(2 * ENVELOPE_W),
        v.y(ENVELOPE_D + AISLE / 2) + 5,
        "Shared aisle for people and robots",
        14,
        600,
        "middle",
        "#5b6474",
    )
    c.add(
        f'<rect x="{v.x(0):.1f}" y="{v.y(ENVELOPE_D + AISLE / 2):.1f}" width="{ENVELOPE_W * v.s:.1f}" '
        f'height="{(ENVELOPE_D + AISLE / 2) * v.s:.1f}" fill="none" stroke="{ACCENT}" '
        'stroke-width="2.5" stroke-dasharray="7 5"/>'
    )
    v.dim_h(0, ENVELOPE_W, -8, f"{ENVELOPE_W} cm")
    v.dim_v(-9, 0, ENVELOPE_D, f"{ENVELOPE_D} cm")
    v.dim_v(-9, ENVELOPE_D, ENVELOPE_D + AISLE, f"aisle {AISLE} cm")
    v.dim_h(0, 3 * ENVELOPE_W, 2 * ENVELOPE_D + AISLE + 8, "three modules: 330 cm", below=False)

    floor = ENVELOPE_W * ENVELOPE_D / 10000
    with_aisle = ENVELOPE_W * (ENVELOPE_D + AISLE / 2) / 10000
    x = 700
    c.text(x, 150, "One module", 16, 600)
    facts = [
        (f"{ENVELOPE_W} × {ENVELOPE_D} cm", f"floor, {floor:.2f} m²".replace(".", ".")),
        (f"{ENVELOPE_H} cm", "height, with room to reach the top"),
        (f"about {with_aisle:.1f} m²", "with its half of the aisle (dashed)"),
        ("24 plants", f"about {24 / with_aisle:.0f} per m² of floor, aisle included"),
        ("about 80 kg", "when the reservoir is full"),
    ]
    for i, (value, label) in enumerate(facts):
        y = 190 + i * 52
        c.text(x, y, value, 22, 600)
        c.text(x, y + 20, label, 13, fill="#5b6474")
    c.text(x, 470, "Each module needs", 16, 600)
    for i, line in enumerate(
        [
            "One power outlet protected by an RCD",
            "Wi-Fi coverage",
            "A level floor that tolerates water",
            "Water by hand for now; no drain",
        ]
    ):
        c.add(f'<circle cx="{x + 4}" cy="{497 + i * 24}" r="2.5" fill="{INK}"/>')
        c.text(x + 16, 502 + i * 24, line, 13)
    c.save("space.svg")


STEPS = [
    ("Assemble the shelf", "Set four decks at 10, 70, 120 and 170 cm. Level it."),
    ("Place the reservoir", "Fit the pump, probes, level sensor and float switch."),
    ("Mount the channels", "Shim the left end 2.5 cm higher than the right."),
    ("Run the feed", "Riser up the left side, one valved line into each channel."),
    ("Run the return", "Each channel drains on the right, down into the lid."),
    ("Add lights and control", "LED bars, fans, air sensor, electronics on top. Plant."),
]


def steps():
    c = Canvas(
        1200,
        980,
        "Build steps",
        "Six drawings showing the prototype shelf being assembled step by step.",
    )
    c.text(40, 44, "Build steps", 24, 600)
    c.text(
        40,
        68,
        "Each step adds the parts shown in colour. Test for leaks with plain water after step 5.",
        14,
        fill="#5b6474",
    )
    for i, (title, note) in enumerate(STEPS):
        col, row = i % 3, i // 3
        left, top = 40 + col * 385, 100 + row * 440
        c.add(
            f'<rect x="{left}" y="{top}" width="365" height="420" rx="10" fill="#fff" stroke="{MUTED}"/>'
        )
        c.add(f'<circle cx="{left + 28}" cy="{top + 30}" r="15" fill="{ACCENT}"/>')
        c.text(left + 28, top + 35.5, str(i + 1), 16, 700, "middle", "#fff")
        c.text(left + 54, top + 36, title, 17, 600)
        c.text(left + 20, top + 400, note, 12.5, fill="#5b6474")
        draw_front(View(c, left + 95, top + 372, 1.62, stage=i + 1))
    c.save("steps.svg")


def wiring():
    c = Canvas(
        1200,
        780,
        "Wiring diagram",
        "Block wiring diagram: sensors on the left, the ESP32 in the middle, switched loads on the right and power along the bottom.",
    )
    c.text(40, 44, "Wiring", 24, 600)
    c.text(
        40,
        68,
        "Pin numbers match firmware/grow_unit/config.example.json. All grounds are joined; they are not drawn.",
        14,
        fill="#5b6474",
    )

    def box(x, y, w, h, title, sub="", fill="#fff"):
        c.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>'
        )
        c.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), title, 13.5, 600, "middle")
        if sub:
            c.text(x + w / 2, y + h / 2 + 15, sub, 11.5, 400, "middle", "#5b6474")

    def wire(points, colour, label=None, at=None):
        d = "M" + "L".join(f"{x} {y}" for x, y in points)
        c.add(
            f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="2.2" stroke-linejoin="round"/>'
        )
        if label:
            x, y = at
            c.add(
                f'<rect x="{x - 3}" y="{y - 11}" width="{len(label) * 6.4 + 6}" height="15" fill="{PAPER}"/>'
            )
            c.text(x, y, label, 11.5, 600, fill=colour)

    signal, bus, v24, v12, v5 = "#2f7fd6", "#2b8a3e", "#c92a2a", "#e8590c", "#9c36b5"

    # ESP32
    c.add(
        f'<rect x="500" y="130" width="200" height="400" rx="10" fill="{BOX}" stroke="{INK}" stroke-width="1.6"/>'
    )
    c.text(600, 160, "ESP32", 17, 700, "middle")
    left_pins = [
        (217, "GPIO 21  SDA"),
        (233, "GPIO 22  SCL"),
        (310, "GPIO 4"),
        (380, "GPIO 16  RX"),
        (450, "GPIO 27"),
    ]
    right_pins = [(210, "GPIO 25"), (290, "GPIO 26"), (370, "GPIO 32"), (450, "GPIO 33")]
    for y, name in left_pins:
        c.text(512, y + 4, name, 12)
    for y, name in right_pins:
        c.text(688, y + 4, name, 12, anchor="end")

    # sensors
    box(60, 110, 150, 46, "SHT31", "air temp, humidity")
    box(250, 185, 130, 60, "ADS1115", "16-bit ADC")
    box(60, 180, 150, 40, "pH board")
    box(60, 232, 150, 40, "EC board")
    box(60, 290, 150, 46, "DS18B20", "water temperature")
    box(60, 358, 150, 46, "A02YYUW", "reservoir level")
    box(60, 428, 150, 46, "Float switch", "low water")
    c.add(f'<rect x="222" y="240" width="20" height="24" rx="3" fill="{LIGHT}" stroke="{INK}"/>')
    c.text(232, 284, "isolator", 11, anchor="middle", fill="#5b6474")

    wire([(210, 133), (440, 133), (440, 225)], bus)
    wire([(380, 215), (440, 215)], bus)
    wire([(440, 225), (500, 225)], bus, "I2C", (450, 216))
    wire([(210, 200), (250, 200)], signal, "A0", (214, 193))
    wire([(210, 252), (222, 252)], signal)
    wire([(242, 252), (262, 252), (262, 245)], signal, "A1", (268, 262))
    wire([(210, 313), (500, 313)], signal, "data, 4.7 kΩ pull-up to 3.3 V", (250, 305))
    wire([(210, 381), (500, 381)], signal, "UART TX to RX", (250, 373))
    wire([(210, 451), (500, 451)], signal, "closed to ground while wet", (250, 443))

    # outputs
    box(790, 130, 130, 350, "", "", "#fff")
    c.text(855, 156, "MOSFET switch", 13.5, 600, "middle")
    c.text(855, 173, "4 channels", 11.5, 400, "middle", "#5b6474")
    loads = [
        (210, "LED bars", "24 V", v24),
        (290, "Pump", "12 V", v12),
        (370, "Fans", "12 V", v12),
        (450, "Heat output", "optional", v24),
    ]
    for y, name, sub, colour in loads:
        wire([(700, y), (790, y)], signal)
        box(1000, y - 23, 150, 46, name, sub)
        wire([(920, y), (1000, y)], colour)
        c.text(855, y + 4, f"ch {loads.index((y, name, sub, colour)) + 1}", 12, anchor="middle")

    # power
    box(60, 620, 170, 60, "Power supply", "mains to 24 V DC", "#f6e3e3")
    box(330, 620, 150, 60, "Converter", "24 V to 5 V")
    box(580, 620, 150, 60, "Converter", "24 V to 12 V")
    wire([(230, 650), (330, 650)], v24, "24 V", (238, 640))
    wire([(280, 650), (280, 715), (960, 715), (960, 520), (905, 520), (905, 480)], v24)
    wire([(540, 715), (540, 650), (580, 650)], v24)
    c.text(640, 707, "24 V to the switch: lights, heat", 11.5, 600, fill=v24)
    wire([(480, 650), (505, 650), (505, 560), (600, 560), (600, 530)], v5, "5 V", (512, 610))
    wire([(730, 650), (830, 650), (830, 480)], v12)
    c.text(700, 560, "12 V: pump, fans", 11.5, 600, fill=v12)
    c.text(
        60,
        752,
        "Fuse each rail next to the supply. Sensors run from the ESP32's 3.3 V pin.",
        13,
        fill="#5b6474",
    )

    # legend
    for i, (colour, label) in enumerate(
        [(signal, "signal"), (bus, "I2C bus"), (v24, "24 V"), (v12, "12 V"), (v5, "5 V")]
    ):
        x = 800 + i * 76
        c.add(f'<path d="M{x} 118h22" stroke="{colour}" stroke-width="3"/>')
        c.text(x + 27, 122, label, 12)
    c.save("wiring.svg")


if __name__ == "__main__":
    overview()
    space()
    steps()
    wiring()
    print(f"wrote 4 drawings to {OUT}")
