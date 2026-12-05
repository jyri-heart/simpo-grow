"""Generate the site concept drawings: `uv run python hardware/site-concept/draw.py`.

Dimensions come from dimensions.py, in metres. Output goes to `images/` next to this file.
"""

from pathlib import Path

import dimensions as d

OUT = Path(__file__).parent / "images"

INK = "#1f2733"
GREY = "#5b6474"
MUTED = "#b9bfc8"
PAPER = "#fbfaf7"
STEEL = "#8a94a3"
WATER = "#2f7fd6"
HEAT = "#d9480f"
PLANT = "#3f9142"
LIGHT = "#f0b429"
GLASS = "#dff1e2"
HALL = "#e6ebf5"
DARK = "#2a3346"
SERVICE = "#f3ead8"
MACHINE = "#e8590c"
CORRIDOR = "#7d8fb3"
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'


class Canvas:
    def __init__(self, width, height, title, desc):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'width="{width}" height="{height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>',
            "<defs>"
            + "".join(
                f'<marker id="{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
                f'markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" '
                f'fill="{colour}"/></marker>'
                for name, colour in (("heat", HEAT), ("ink", INK), ("water", WATER))
            )
            + "</defs>",
            f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        ]

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, content, size=13, weight=400, anchor="start", fill=INK, rotate=None):
        turn = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ""
        self.add(
            f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}"{turn}>{content}</text>'
        )

    def rect(self, x, y, w, h, fill, stroke=INK, width=1.4, radius=0, extra=""):
        self.add(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'
        )

    def line(self, points, stroke=INK, width=1.4, extra=""):
        path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        self.add(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>'
        )

    def dim(self, a, b, label, offset=16, vertical=False):
        """A dimension line between two points, with arrowheads and a label."""
        self.line([a, b], INK, 1, 'marker-start="url(#ink)" marker-end="url(#ink)"')
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if vertical:
            self.text(mx - 8, my, label, 12, 600, "middle", rotate=-90)
        else:
            self.text(mx, my + offset, label, 12, 600, "middle")

    def tag(self, number, x, y):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="{INK}"/>')
        self.text(x, y + 4.2, str(number), 12, 700, "middle", "#fff")

    def legend(self, x, y, items, title="Key", row=28):
        """Numbered entries of (number, label) or (number, label, second line)."""
        self.text(x, y, title, 16, 600)
        for i, (number, label, *more) in enumerate(items):
            top = y + 30 + i * row
            self.tag(number, x + 10, top - 4)
            self.text(x + 30, top, label, 13, 600 if more else 400)
            if more:
                self.text(x + 30, top + 17, more[0], 12, fill=GREY)

    def person(self, x, floor_y, scale):
        """A 1.8 m figure for scale, standing at x."""
        h = 1.8 * scale
        self.add(
            f'<circle cx="{x:.1f}" cy="{floor_y - h + 0.13 * scale:.1f}" r="{0.13 * scale:.1f}" fill="{GREY}"/>'
        )
        self.line([(x, floor_y - h + 0.3 * scale), (x, floor_y - 0.8 * scale)], GREY, 0.2 * scale)
        self.line(
            [(x - 0.04 * scale, floor_y - 0.8 * scale), (x - 0.12 * scale, floor_y)],
            GREY,
            0.11 * scale,
        )
        self.line(
            [(x + 0.04 * scale, floor_y - 0.8 * scale), (x + 0.12 * scale, floor_y)],
            GREY,
            0.11 * scale,
        )

    def save(self, name):
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text("\n".join([*self.parts, "</svg>"]) + "\n")


def plants(c, x, y, width, scale, count):
    """A row of leafy heads standing on a surface at height y."""
    for i in range(count):
        cx = x + (i + 0.5) * width / count
        r = min(0.16 * scale, width / count * 0.48)
        c.add(
            f'<ellipse cx="{cx:.1f}" cy="{y - r * 0.7:.1f}" rx="{r:.1f}" ry="{r * 0.8:.1f}" fill="{PLANT}"/>'
        )


def site_plan():
    c = Canvas(
        1200,
        760,
        "Example site plan",
        "Plan view of a data centre with rack halls on two sides, a glasshouse to the south and a service building to the north.",
    )
    c.text(40, 44, "Site concept: growing wrapped around a data centre", 24, 600)
    c.text(
        40,
        68,
        "An example layout to show the zones and flows. Sizes are planning assumptions, not a design.",
        14,
        fill=GREY,
    )
    s, ox, oy = 5.0, -250, 40  # pixels per metre and the offset of the plan on the page

    def zone(spec, fill, title, sub, number, text_fill=INK, centre_tag=False):
        x, y, w, h = spec
        c.rect(ox + x * s, oy + y * s, w * s, h * s, fill)
        cx, cy = ox + (x + w / 2) * s, oy + (y + h / 2) * s
        c.text(cx, cy - 2, title, 14, 600, "middle", text_fill)
        c.text(cx, cy + 16, sub, 11.5, 400, "middle", text_fill if text_fill != INK else GREY)
        if not centre_tag:
            c.tag(number, ox + x * s + 16, oy + y * s + 16)

    # road and delivery robots
    road_y = oy + 14 * s
    c.rect(ox + 56 * s, road_y, 128 * s, 7 * s, "#e3e0d8", "none")
    c.text(ox + 60 * s, road_y + 4.6 * s, "Road", 12, 600, fill=GREY)
    kx, ky, kw, _ = d.KITCHEN
    for i in range(3):
        c.rect(ox + (kx + 8 + i * 9) * s, oy + (ky - 5.2) * s, 3 * s, 2 * s, "#fff", INK, 1, 3)
    c.line(
        [(ox + (kx + kw / 2) * s, oy + (ky - 6) * s), (ox + (kx + kw / 2) * s, road_y + 7 * s + 3)],
        INK,
        1.4,
        'stroke-dasharray="5 4" marker-end="url(#ink)"',
    )
    c.text(ox + (kx + 37) * s, oy + (ky - 3.6) * s, "delivery robots", 12, fill=GREY)

    zone(d.NURSERY, SERVICE, "Nursery", "seeding, germination", 5)
    zone(d.KITCHEN, SERVICE, "Kitchen and dispatch", "washing, cooking, packing", 6)
    zone(d.RECOVERY, SERVICE, "Nutrient recovery", "composting, water treatment", 7)
    zone(d.RACK_HALL_WEST, HALL, "", "", 2, centre_tag=True)
    zone(d.RACK_HALL_EAST, HALL, "", "", 2, centre_tag=True)
    zone(d.DATA_CENTRE, DARK, "Data centre", "source of heat, all year", 1, "#fff")
    zone(d.GLASSHOUSE, GLASS, "Glasshouse", "fruiting crops on high wires, daylight plus lamps", 3)

    # rack modules inside the halls
    for hx, hy, hw, hh in (d.RACK_HALL_WEST, d.RACK_HALL_EAST):
        zx, zw = d.rack_zone((hx, hy, hw, hh))
        gap = (zw - d.MODULES_PER_HALL * d.MODULE_W) / (d.MODULES_PER_HALL + 1)
        for i in range(d.MODULES_PER_HALL):
            mx = zx + gap + i * (d.MODULE_W + gap)
            my = hy + 0.8  # work cells at the north end, by the corridor
            for side in (0, d.RACK_D + d.AISLE_W):
                c.rect(
                    ox + (mx + side) * s,
                    oy + (my + d.WORK_CELL_L) * s,
                    d.RACK_D * s,
                    d.RACK_L * s,
                    PLANT,
                    "none",
                    0,
                    0,
                    'opacity="0.75"',
                )
            c.rect(
                ox + mx * s,
                oy + my * s,
                d.MODULE_W * s,
                d.WORK_CELL_L * s,
                MACHINE,
                "none",
                0,
                0,
                'opacity="0.8"',
            )
        lane_y = hy + 0.8 + d.MODULE_L
        c.rect(
            ox + zx * s,
            oy + lane_y * s,
            zw * s,
            d.TRANSFER_LANE_W * s,
            "#c9ced6",
            "none",
            0,
        )
        c.tag(2, ox + (zx + zw / 2) * s, oy + (hy + hh / 2) * s)

    # service corridor, drawn over the edges of the buildings it runs through
    for spec in (d.SPINE, d.SIDE_WEST, d.SIDE_EAST):
        x, y, w, h = spec
        c.rect(ox + x * s, oy + y * s, w * s, h * s, CORRIDOR, "none", 0)
    sx, sy, sw, sh = d.SPINE
    c.line(
        [
            (ox + (sx + 2) * s, oy + (sy + sh / 2) * s),
            (ox + (sx + sw - 2) * s, oy + (sy + sh / 2) * s),
        ],
        "#fff",
        1.4,
        'stroke-dasharray="6 5"',
    )
    c.tag(8, ox + (sx + sw / 2 + 12) * s, oy + (sy + sh / 2) * s)

    # glasshouse rows
    gx, gy, gw, gh = d.GLASSHOUSE
    for i in range(1, 12):
        y = oy + (gy + i * gh / 12) * s
        if not gy + gh / 2 - 6 < gy + i * gh / 12 < gy + gh / 2 + 6:
            c.line(
                [(ox + (gx + 3) * s, y), (ox + (gx + gw - 3) * s, y)], PLANT, 1.6, 'opacity="0.55"'
            )

    # heat flows
    dx, dy, dw, dh = d.DATA_CENTRE
    for i in range(5):
        x = ox + (dx + 8 + i * 11) * s
        c.line(
            [(x, oy + (dy + dh - 4) * s), (x, oy + (dy + dh + 7) * s)],
            HEAT,
            3,
            'marker-end="url(#heat)"',
        )
    for x1, x2 in ((dx + 3, dx - 5), (dx + dw - 3, dx + dw + 5)):
        c.line(
            [(ox + x1 * s, oy + (dy + 8) * s), (ox + x2 * s, oy + (dy + 8) * s)],
            HEAT,
            1.6,
            'marker-end="url(#heat)"',
        )
    c.tag(4, ox + (dx + dw - 2) * s, oy + (dy + dh + 4) * s)

    # dimensions, north arrow, scale bar
    c.dim((ox + 70 * s, oy + 129 * s), (ox + 170 * s, oy + 129 * s), "100 m")
    c.dim((ox + 63 * s, oy + 30 * s), (ox + 63 * s, oy + 125 * s), "95 m", vertical=True)
    nx, ny = ox + 178 * s, oy + 40 * s
    c.line([(nx, ny + 28), (nx, ny)], INK, 1.6, 'marker-end="url(#ink)"')
    c.text(nx, ny - 8, "N", 13, 700, "middle")

    c.legend(
        730,
        130,
        [
            (1, "Data centre", "Waste heat leaves as warm water, all year"),
            (2, "Rack halls", "Four modules each. Leafy greens in stacked trays, moved by cranes"),
            (3, "Glasshouse", "Tomatoes, cucumbers, peppers, strawberries. On the sunny side"),
            (4, "Heat loop", "Most of the heat goes to the glasshouse"),
            (5, "Nursery", "Seeds become seedlings and are set into trays"),
            (6, "Kitchen and dispatch", "Harvest becomes meals. Delivery robots leave from here"),
            (7, "Nutrient recovery", "Plant and food waste returns as nutrients"),
            (8, "Service corridor", "Warm and indoors. Carriers take crates to the kitchen"),
        ],
        "Zones",
        row=40,
    )
    c.add(f'<path d="M730 480H1160" stroke="{MUTED}"/>')
    c.line([(740, 510), (776, 510)], HEAT, 3, 'marker-end="url(#heat)"')
    c.text(790, 514, "Heat from the data centre", 13)
    c.rect(740, 532, 14, 14, PLANT, "none", 0, 0, 'opacity="0.75"')
    c.text(790, 544, "Growing racks", 13)
    c.rect(740, 560, 14, 14, MACHINE, "none", 0, 0, 'opacity="0.8"')
    c.text(790, 572, "Work cells, where robots handle trays", 13)
    c.rect(740, 588, 14, 14, CORRIDOR, "none", 0)
    c.text(790, 600, "Service corridor", 13)
    c.rect(740, 616, 14, 14, "#c9ced6", "none", 0)
    c.text(790, 628, "Transfer lane for the cranes", 13)
    c.text(730, 668, "A concept. Nothing here is engineered or costed.", 13, 600, fill=HEAT)
    c.save("site-plan.svg")


def rack_module():
    c = Canvas(
        1200,
        990,
        "Rack module",
        "Cross-section and side view of a rack module: two twelve-level racks either side of an aisle with a stacker crane on rails.",
    )
    c.text(40, 44, "Rack module: trays come to the robots", 24, 600)
    c.text(
        40,
        68,
        "Two racks face one aisle. A crane on rails carries trays between their rack positions and a work cell on the floor.",
        14,
        fill=GREY,
    )

    # ---- cross-section, looking along the aisle
    s, left, floor = 62, 150, 600
    c.text(left + d.MODULE_W * s / 2, 104, "CROSS-SECTION", 12, 700, "middle", GREY)

    def x(m):
        return left + m * s

    def y(m):
        return floor - m * s

    c.line([(x(-1.6), floor), (x(d.MODULE_W + 0.9), floor)], INK, 1.6)
    c.line([(x(-0.5), y(d.HALL_H)), (x(d.MODULE_W + 0.5), y(d.HALL_H))], STEEL, 3)
    top = d.FIRST_LEVEL + d.LEVELS * d.LEVEL_PITCH
    carried = 7  # the level the crane is serving in the drawing
    for side_x, service_x in ((0, -0.12), (d.RACK_D + d.AISLE_W, d.MODULE_W + 0.12)):
        for post in (side_x, side_x + d.RACK_D - 0.06):
            c.rect(x(post), y(top), 0.06 * s, top * s, "#e3e7ec", STEEL, 1)
        c.line([(x(service_x), y(top)), (x(service_x), y(0.2))], WATER, 3)
        for level in range(d.LEVELS):
            z = d.FIRST_LEVEL + level * d.LEVEL_PITCH
            c.rect(
                x(side_x), y(z + d.LEVEL_PITCH - 0.06), d.RACK_D * s, 0.035 * s, LIGHT, "none", 0
            )
            if side_x and level == carried:
                continue  # this tray is on the crane
            tray_x = side_x + (d.RACK_D - d.TRAY_D) / 2
            c.rect(x(tray_x), y(z + 0.07), d.TRAY_D * s, 0.07 * s, "#fff", INK, 1)
            plants(c, x(tray_x), y(z + 0.07), d.TRAY_D * s, s, 6)

    # crane
    mid = d.RACK_D + d.AISLE_W / 2
    c.rect(x(mid - 0.45), y(0.12), 0.9 * s, 0.12 * s, MACHINE, "none", 0)
    c.rect(x(mid - 0.35), y(d.HALL_H - 0.25), 0.7 * s, 0.1 * s, MACHINE, "none", 0)
    c.rect(x(mid - 0.07), y(d.HALL_H - 0.25), 0.14 * s, (d.HALL_H - 0.37) * s, MACHINE, "none", 0)
    cz = d.FIRST_LEVEL + carried * d.LEVEL_PITCH
    c.rect(x(mid - 0.62), y(cz + 0.02), 1.24 * s, 0.1 * s, INK, "none", 0)
    c.rect(x(mid - 0.6), y(cz + 0.1), d.TRAY_D * s, 0.07 * s, "#fff", INK, 1)
    plants(c, x(mid - 0.6), y(cz + 0.1), d.TRAY_D * s, s, 6)
    c.line(
        [(x(mid + 0.62), y(cz - 0.02)), (x(d.RACK_D + d.AISLE_W + 1.1), y(cz - 0.02))],
        INK,
        2,
        'stroke-dasharray="6 4" marker-end="url(#ink)"',
    )

    c.person(x(-1.0), floor, s)
    c.dim((x(0), floor + 22), (x(d.MODULE_W), floor + 22), f"{d.MODULE_W:.1f} m")
    c.dim((x(d.RACK_D), floor + 56), (x(d.RACK_D + d.AISLE_W), floor + 56), f"aisle {d.AISLE_W} m")
    c.dim((x(-0.75), floor), (x(-0.75), y(d.HALL_H)), f"{d.HALL_H} m", vertical=True)
    c.dim(
        (x(d.MODULE_W + 0.6), y(d.FIRST_LEVEL + 3 * d.LEVEL_PITCH)),
        (x(d.MODULE_W + 0.6), y(d.FIRST_LEVEL + 4 * d.LEVEL_PITCH)),
        "",
        vertical=True,
    )
    c.text(
        x(d.MODULE_W + 0.75),
        y(d.FIRST_LEVEL + 3.5 * d.LEVEL_PITCH) + 4,
        f"{d.LEVEL_PITCH} m per level",
        12,
        600,
    )

    for number, px, py in (
        (1, x(mid) + 48, y(0.3)),
        (2, x(mid) + 40, y(d.HALL_H - 0.2)),
        (3, x(mid) + 24, y(5.6)),
        (4, x(mid - 0.2), y(cz + 0.55)),
        (5, x(0.65), y(top + 0.3)),
        (6, x(-0.12) - 18, y(3.2)),
    ):
        c.tag(number, px, py)

    c.legend(
        560,
        130,
        [
            (1, "Floor rail. Carries the crane along the aisle"),
            (2, "Top guide rail. Keeps the mast upright"),
            (3, "Mast. The carriage rides up and down it"),
            (4, "Carriage with telescopic forks, carrying a tray"),
            (5, f"Rack. {d.LEVELS} levels, lamps under every level"),
            (6, "Feed and return pipes, fixed to the rack"),
        ],
        "Parts",
    )
    c.add(f'<path d="M560 340H1160" stroke="{MUTED}"/>')
    c.text(560, 372, "One module", 16, 600)
    facts = [
        (f"{d.MODULE_TRAYS} trays", f"{d.LEVELS} levels × {d.POSITIONS} positions × 2 sides"),
        (f"{d.MODULE_SITES:,} plant sites".replace(",", " "), f"{d.TRAY_SITES} per tray"),
        (
            f"{d.MODULE_W:.1f} × {d.MODULE_L:.0f} m",
            f"about {d.MODULE_FLOOR:.0f} m² of floor, {d.HALL_H} m high",
        ),
        (
            f"{d.MODULE_CANOPY:.0f} m² of crop",
            f"about {d.MODULE_CANOPY / d.MODULE_FLOOR:.0f} times the floor it stands on",
        ),
    ]
    for i, (value, label) in enumerate(facts):
        col, row = i % 2, i // 2
        c.text(560 + col * 300, 408 + row * 62, value, 21, 600)
        c.text(560 + col * 300, 428 + row * 62, label, 12.5, fill=GREY)
    c.text(560, 540, "Planning assumptions, not engineered values.", 13, 600, fill=HEAT)

    # ---- side view along the aisle
    s2, left2, floor2 = 30, 90, 940
    c.text(left2, 700, "SIDE VIEW ALONG THE AISLE", 12, 700, fill=GREY)
    c.line([(left2 - 20, floor2), (left2 + d.MODULE_L * s2 + 30, floor2)], INK, 1.6)
    for level in range(d.LEVELS):
        z = d.FIRST_LEVEL + level * d.LEVEL_PITCH
        for position in range(d.POSITIONS):
            px = left2 + position * d.POSITION_PITCH * s2 + 2
            c.rect(
                px,
                floor2 - (z + 0.3) * s2,
                d.TRAY_L * s2,
                0.3 * s2,
                PLANT,
                "none",
                0,
                1,
                'opacity="0.7"',
            )
    for position in range(d.POSITIONS + 1):
        px = left2 + position * d.POSITION_PITCH * s2
        c.line([(px, floor2), (px, floor2 - top * s2)], STEEL, 1)
    crane_x = left2 + 4.5 * d.POSITION_PITCH * s2
    c.line([(left2, floor2 - 3), (left2 + d.MODULE_L * s2, floor2 - 3)], MACHINE, 3)
    c.line(
        [
            (left2, floor2 - (d.HALL_H - 0.3) * s2),
            (left2 + d.MODULE_L * s2, floor2 - (d.HALL_H - 0.3) * s2),
        ],
        MACHINE,
        2,
    )
    c.rect(
        crane_x - 4, floor2 - (d.HALL_H - 0.3) * s2, 8, (d.HALL_H - 0.3) * s2, MACHINE, "none", 0
    )
    c.rect(
        crane_x - d.TRAY_L * s2 / 2,
        floor2 - (cz + 0.35) * s2,
        d.TRAY_L * s2,
        0.35 * s2,
        INK,
        "none",
        0,
        1,
    )
    c.line(
        [(crane_x + 50, floor2 - 1.2 * s2), (crane_x + 130, floor2 - 1.2 * s2)],
        INK,
        1.4,
        'marker-end="url(#ink)" marker-start="url(#ink)"',
    )
    cell_x = left2 + d.RACK_L * s2
    c.rect(
        cell_x + 4,
        floor2 - 3.2 * s2,
        d.WORK_CELL_L * s2 - 4,
        3.2 * s2 - 4,
        "#fff3e8",
        MACHINE,
        1.4,
        4,
    )
    c.rect(cell_x + 16, floor2 - 1.0 * s2, d.TRAY_L * s2, 0.12 * s2, "#fff", INK, 1)
    c.line(
        [
            (cell_x + 96, floor2 - 4),
            (cell_x + 96, floor2 - 2.0 * s2),
            (cell_x + 60, floor2 - 2.6 * s2),
            (cell_x + 46, floor2 - 1.45 * s2),
        ],
        INK,
        4,
    )
    c.text(cell_x + d.WORK_CELL_L * s2 / 2, floor2 - 3.2 * s2 - 8, "Work cell", 13, 600, "middle")
    c.dim((left2, floor2 + 18), (cell_x, floor2 + 18), f"racks {d.RACK_L:.0f} m")
    c.person(left2 - 12, floor2, s2)
    c.save("rack-module.svg")


def glasshouse():
    c = Canvas(
        1200,
        600,
        "Glasshouse with pipe rails",
        "Cross-section of glasshouse crop rows with heating pipes on the floor that double as rails for a robot trolley, and an overhead guide rail above each path.",
    )
    c.text(40, 44, "Glasshouse: the heating pipes are the rails", 24, 600)
    c.text(
        40,
        68,
        "Warm water from the data centre runs through pipes between the crop rows. Robot trolleys ride on the same pipes.",
        14,
        fill=GREY,
    )
    s, left, floor = 70, 110, 520

    def x(m):
        return left + m * s

    def y(m):
        return floor - m * s

    rows = 5
    width = rows * d.ROW_PITCH
    c.line([(x(-0.9), floor), (x(width + 0.3), floor)], INK, 1.6)
    c.line(
        [
            (x(-0.4), y(d.GLASSHOUSE_H - 1.2)),
            (x(width / 2), y(d.GLASSHOUSE_H)),
            (x(width + 0.2), y(d.GLASSHOUSE_H - 1.2)),
        ],
        STEEL,
        2,
    )
    c.line([(x(-0.4), y(d.GLASSHOUSE_H - 1.2)), (x(-0.4), floor)], STEEL, 2)
    c.line([(x(-0.2), y(d.WIRE_H)), (x(width), y(d.WIRE_H))], INK, 1)
    for row in range(rows):
        cx = x(0.4 + row * d.ROW_PITCH)
        c.rect(cx - 0.14 * s, y(d.GUTTER_H), 0.28 * s, 0.1 * s, "#fff", INK, 1)
        c.line([(cx, y(d.GUTTER_H + 0.1)), (cx, y(d.WIRE_H))], PLANT, 2.5)
        for k in range(12):
            z = d.GUTTER_H + 0.35 + k * 0.27
            side = 1 if k % 2 else -1
            c.add(
                f'<ellipse cx="{cx + side * 0.16 * s:.1f}" cy="{y(z):.1f}" rx="{0.17 * s:.1f}" ry="{0.07 * s:.1f}" fill="{PLANT}" opacity="0.85"/>'
            )
            if k % 4 == 1:
                c.add(
                    f'<circle cx="{cx - side * 0.1 * s:.1f}" cy="{y(z - 0.1):.1f}" r="{0.06 * s:.1f}" fill="#d9372a"/>'
                )
        c.rect(cx - 0.2 * s, y(d.WIRE_H + 0.5), 0.4 * s, 0.07 * s, LIGHT, "none", 0)
        if row < rows - 1:
            path_x = 0.4 + (row + 0.5) * d.ROW_PITCH
            for pipe in (-0.28, 0.28):
                c.add(
                    f'<circle cx="{x(path_x + pipe):.1f}" cy="{y(0.1):.1f}" r="{0.045 * s:.1f}" fill="{HEAT}"/>'
                )
    # robot trolley on the second path
    rx = 0.4 + 1.5 * d.ROW_PITCH
    c.rect(x(rx - 0.34), y(0.36), 0.68 * s, 0.2 * s, DARK, "none", 0, 3)
    for wheel in (-0.28, 0.28):
        c.add(
            f'<circle cx="{x(rx + wheel):.1f}" cy="{y(0.17):.1f}" r="{0.07 * s:.1f}" fill="{INK}"/>'
        )
    c.line(
        [
            (x(rx - 0.2), y(0.36)),
            (x(rx + 0.2), y(1.3)),
            (x(rx - 0.2), y(1.3)),
            (x(rx + 0.2), y(2.2)),
        ],
        MACHINE,
        3,
    )
    c.rect(x(rx - 0.3), y(2.32), 0.6 * s, 0.1 * s, DARK, "none", 0, 2)
    c.line([(x(rx - 0.18), y(2.32)), (x(rx - 0.18), y(2.75)), (x(rx - 0.5), y(3.05))], MACHINE, 4)
    c.line([(x(rx), y(0.36)), (x(rx), y(d.GUIDE_H + 0.03))], DARK, 2.5)  # guide post
    for row in range(rows - 1):  # overhead guide channel above every path, hung from the roof
        gx = x(0.4 + (row + 0.5) * d.ROW_PITCH)
        c.line([(gx, y(d.GUIDE_H + 0.06)), (gx, y(d.WIRE_H))], STEEL, 1)
        c.rect(gx - 0.05 * s, y(d.GUIDE_H + 0.06), 0.1 * s, 0.06 * s, "none", INK, 1.6)
    c.person(x(-0.65), floor, s)

    c.tag(1, x(0.4 + 0.5 * d.ROW_PITCH), y(0.1) - 22)
    c.tag(2, x(rx) + 44, y(1.3))
    c.tag(3, x(0.4 + 3 * d.ROW_PITCH) + 30, y(3.2))
    c.tag(4, x(0.4 + 3 * d.ROW_PITCH) + 30, y(d.WIRE_H + 0.5))
    c.tag(5, x(0.4 + 2.5 * d.ROW_PITCH) + 20, y(d.GUIDE_H + 0.03))
    c.dim(
        (x(0.4 + 2 * d.ROW_PITCH), floor + 22),
        (x(0.4 + 3 * d.ROW_PITCH), floor + 22),
        f"rows {d.ROW_PITCH} m apart",
    )
    c.dim((x(width + 0.1), floor), (x(width + 0.1), y(d.WIRE_H)), "", vertical=True)
    c.text(x(width + 0.2), y(d.WIRE_H / 2), f"wire at {d.WIRE_H} m", 12, 600)

    c.legend(
        770,
        130,
        [
            (1, "Pipe rail", "Two heating pipes per path, carrying the data centre's warm water"),
            (2, "Robot trolley with a lift", "Rides the pipes and reaches the whole plant"),
            (3, "High-wire crop", "Grows from a hanging gutter up to a wire"),
            (4, "Lamps", "For the dark season"),
            (5, "Overhead guide rail", f"At {d.GUIDE_H} m. A roller on the trolley runs in it"),
        ],
        "Parts",
        row=44,
    )
    c.add(f'<path d="M770 364H1160" stroke="{MUTED}"/>')
    for i, line in enumerate(
        [
            "Pipe rails are the standard way to heat and work a",
            "modern glasshouse, so the heat loop and the robot",
            "tracks cost one installation, not two.",
            "",
            "A trolley changes row on a flat concrete path at the",
            "end of the rows, where it drives on its own wheels.",
            "",
            "The guide rail carries no weight. It holds the top of",
            "the trolley, so a tall machine on a narrow rail cannot",
            "tip over.",
        ]
    ):
        c.text(770, 392 + i * 20, line, 13)
    c.save("glasshouse.svg")


def level_cassette():
    c = Canvas(
        1200,
        760,
        "Level cassette",
        "Cross-section of one side of a rack: the crane's forks set a level cassette with lamps and a gutter down onto hooks on the uprights, where it plugs into water and power.",
    )
    c.text(40, 44, "Level cassette: the crane fits out its own rack", 24, 600)
    c.text(
        40,
        68,
        "Tray supports, lamps and gutter are one part the size of a tray. The crane carries it like a tray and sets it on hooks.",
        14,
        fill=GREY,
    )
    s, left, floor = 260, 340, 690
    base = 3.0  # height of the lowest level shown, in metres

    def x(m):
        return left + m * s

    def y(m):
        return floor - (m - base) * s

    front, back = 0.0, d.RACK_D - 0.06
    for post in (front, back):
        c.rect(x(post), y(base + 1.75), 0.06 * s, 1.75 * s, "#e3e7ec", STEEL, 1)
    riser = back + 0.13
    c.line([(x(riser), y(base + 1.75)), (x(riser), y(base))], WATER, 5)
    c.line([(x(riser + 0.05), y(base + 1.75)), (x(riser + 0.05), y(base))], LIGHT, 5)

    def cassette(z, dx=0.0, seated=True, tray=True):
        """A cassette whose tray supports are at height z, shifted dx towards the aisle."""
        x0 = 0.06 + dx
        w = d.RACK_D - 0.12
        c.rect(x(x0), y(z), w * s, 0.05 * s, "#cfd6df", INK, 1.2)  # side rail
        c.rect(x(x0 + 0.05), y(z - 0.05), (w - 0.25) * s, 0.03 * s, LIGHT, "none", 0)  # lamps
        c.rect(x(x0 + w - 0.16), y(z - 0.05), 0.12 * s, 0.07 * s, "#fff", WATER, 2)  # gutter
        for hook in (x0 - 0.03, x0 + w - 0.03):
            c.rect(x(hook), y(z + 0.03), 0.06 * s, 0.03 * s, INK, "none", 0)
            c.rect(
                x(hook + 0.035 if hook > x0 else hook),
                y(z + 0.03),
                0.025 * s,
                0.09 * s,
                INK,
                "none",
                0,
            )
        plug = x0 + w + 0.03
        c.rect(x(plug - 0.03), y(z - 0.01), 0.06 * s, 0.035 * s, WATER, "none", 0)
        if seated:
            c.line([(x(plug + 0.03), y(z - 0.027)), (x(riser), y(z - 0.027))], WATER, 3)
        if tray:
            tx = x0 + (w - d.TRAY_D) / 2
            c.rect(x(tx), y(z + 0.07), d.TRAY_D * s, 0.07 * s, "#fff", INK, 1)
            plants(c, x(tx), y(z + 0.07), d.TRAY_D * s, s, 6)

    low, mid, high = base + 0.25, base + 0.75, base + 1.25
    for z in (low, mid, high):  # the pockets on the uprights, at every level
        for post in (front, back):
            c.rect(x(post + 0.012), y(z + 0.0), 0.036 * s, 0.04 * s, "#fff", INK, 1)
    cassette(low)
    cassette(mid + 0.5, dx=0.0, tray=False)
    # the cassette on the forks, on its way in to the middle level
    dx = -0.75
    cassette(mid + 0.09, dx=dx, seated=False, tray=False)
    c.rect(x(dx - 0.25), y(mid - 0.035), 1.45 * s, 0.045 * s, MACHINE, "none", 0)
    c.rect(x(dx - 0.33), y(base + 1.7), 0.09 * s, 1.7 * s, MACHINE, "none", 0)
    c.line(
        [(x(dx + 0.55), y(mid + 0.2)), (x(dx + 0.95), y(mid + 0.2))],
        INK,
        1.6,
        'marker-end="url(#ink)"',
    )
    c.line([(x(0.6), y(mid + 0.2)), (x(0.6), y(mid + 0.08))], INK, 1.6, 'marker-end="url(#ink)"')
    c.dim((x(-1.2), y(low)), (x(-1.2), y(mid)), f"{d.LEVEL_PITCH} m", vertical=True)
    c.dim((x(0.0), y(base) + 26), (x(d.RACK_D), y(base) + 26), f"rack {d.RACK_D} m")

    c.tag(1, x(0.6), y(mid + 0.5) - 26)
    c.tag(2, x(0.5), y(mid + 0.5) + 22)
    c.tag(3, x(back - 0.13), y(mid + 0.5) + 40)
    c.tag(4, x(back + 0.03), y(low + 0.1))
    c.tag(5, x(riser + 0.2), y(low - 0.027))
    c.tag(6, x(riser + 0.2), y(base + 1.6))
    c.tag(7, x(dx + 0.2), y(mid - 0.035) + 34)
    c.tag(8, x(0.6), y(low + 0.14) - 40)
    c.legend(
        800,
        130,
        [
            (1, "Side rails", "The tray stands on them. Same pockets underneath as a tray."),
            (2, "Lamp bars", "Light the tray below. In the 3D model they sit inside the frame."),
            (3, "Gutter and feed", "Water in at the back, drain out the same way."),
            (4, "Hooks in tapered pockets", "The cassette centres itself as it is lowered."),
            (5, "Water coupling", "Closes on both sides when apart. Mates on the way down."),
            (6, "Risers on the upright", "Water and power, fitted at the factory."),
            (7, "Crane forks", "In at 9 cm above the hooks, then down."),
            (8, "Tray", "Put in by the same crane afterwards."),
        ],
        row=44,
    )
    for i, line in enumerate(
        [
            "Not designed in detail and not tested. Open points: a water",
            "coupling that seals after thousands of matings, how the crane",
            "sees that all four hooks are home, and a locking pawl that a",
            "robot can release again for repairs.",
        ]
    ):
        c.text(800, 540 + i * 20, line, 13)
    c.save("level-cassette.svg")


if __name__ == "__main__":
    site_plan()
    rack_module()
    glasshouse()
    level_cassette()
    print(f"module: {d.MODULE_W:.1f} x {d.MODULE_L:.0f} m, {d.MODULE_FLOOR:.0f} m2 floor")
    print(f"trays {d.MODULE_TRAYS}, sites {d.MODULE_SITES}, canopy {d.MODULE_CANOPY:.0f} m2")
    print(f"lighting at 100-200 W/m2: {d.MODULE_CANOPY * 0.1:.0f}-{d.MODULE_CANOPY * 0.2:.0f} kW")
    print(f"heads per day on a 35-day cycle: {d.MODULE_SITES / 35:.0f}")
