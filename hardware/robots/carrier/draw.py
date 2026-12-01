"""Generate the Carrier wiring diagram: `uv run python hardware/robots/carrier/draw.py`."""

from pathlib import Path

OUT = Path(__file__).parent / "images"

INK = "#1f2733"
GREY = "#5b6474"
PAPER = "#fbfaf7"
POWER = "#c92a2a"  # battery voltage
LOW = "#9c36b5"  # 5 V
DATA = "#2f7fd6"
SAFE = "#e8590c"  # safety circuit
FONT = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'


def wiring():
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 700" width="1200" height="700" '
        'role="img" aria-labelledby="t d">',
        '<title id="t">Carrier wiring</title><desc id="d">Block diagram of the Carrier\'s power, '
        "safety and data wiring.</desc>",
        f'<rect width="1200" height="700" fill="{PAPER}"/>',
    ]

    def text(x, y, content, size=13, weight=400, anchor="start", fill=INK):
        parts.append(
            f'<text x="{x}" y="{y}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{content}</text>'
        )

    def box(x, y, w, h, title, sub="", fill="#fff"):
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>'
        )
        text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), title, 13.5, 600, "middle")
        if sub:
            text(x + w / 2, y + h / 2 + 15, sub, 11.5, 400, "middle", GREY)

    def wire(points, colour, label=None, at=None, dashed=False):
        path = "M" + "L".join(f"{x} {y}" for x, y in points)
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        parts.append(
            f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="2.4" stroke-linejoin="round"{dash}/>'
        )
        if label:
            x, y = at
            parts.append(
                f'<rect x="{x - 3}" y="{y - 11}" width="{len(label) * 6.3 + 6}" height="15" fill="{PAPER}"/>'
            )
            text(x, y, label, 11.5, 600, fill=colour)

    text(40, 44, "Carrier wiring", 24, 600)
    text(
        40,
        68,
        "Motor power passes through a contactor that only the safety circuit can hold closed. Grounds are joined and not drawn.",
        14,
        fill=GREY,
    )

    # power path along the top
    box(40, 120, 150, 64, "Battery", "36 V, with its own BMS", "#f6e3e3")
    box(240, 120, 110, 64, "Fuse", "main, at the battery")
    box(400, 120, 150, 64, "Contactor", "rated for DC")
    box(640, 120, 190, 64, "Motor controller", "hoverboard mainboard")
    box(920, 100, 130, 46, "Left hub motor")
    box(920, 158, 130, 46, "Right hub motor")
    wire([(190, 152), (240, 152)], POWER)
    wire([(350, 152), (400, 152)], POWER, "36 V", (358, 143))
    wire([(550, 152), (640, 152)], POWER, "switched", (562, 143))
    wire([(830, 140), (880, 140), (880, 123), (920, 123)], POWER)
    wire([(830, 164), (880, 164), (880, 181), (920, 181)], POWER)

    # always-on low voltage
    box(240, 260, 150, 60, "Converter", "36 V to 5 V")
    wire([(375, 152), (375, 220), (315, 220), (315, 260)], POWER, "unswitched", (322, 236))
    box(480, 250, 170, 80, "Raspberry Pi", "navigation, ROS 2")
    box(480, 400, 170, 80, "Safety controller", "ESP32")
    wire([(390, 290), (480, 290)], LOW, "5 V", (420, 281))
    wire([(440, 290), (440, 440), (480, 440)], LOW)

    # data
    wire([(650, 275), (735, 275), (735, 184)], DATA, "serial: speed commands", (660, 266))
    wire([(565, 330), (565, 400)], DATA, "serial: status", (575, 370))
    box(740, 300, 130, 46, "Lidar")
    box(740, 358, 130, 46, "Camera")
    wire([(650, 305), (700, 305), (700, 323), (740, 323)], DATA, "USB", (704, 315))
    wire([(650, 315), (690, 315), (690, 381), (740, 381)], DATA)

    # safety circuit
    box(60, 400, 150, 60, "Emergency stop", "button, opens when pressed", "#fff3e8")
    box(60, 500, 150, 60, "Bumper switches", "front and rear", "#fff3e8")
    box(480, 540, 170, 60, "Contactor coil", "closed only when all agree", "#fff3e8")
    wire(
        [(210, 430), (300, 430), (300, 570), (480, 570)],
        SAFE,
        "in series with the coil",
        (310, 562),
    )
    wire([(210, 530), (260, 530), (260, 455), (480, 455)], SAFE, "to an input", (300, 446))
    wire([(565, 480), (565, 540)], SAFE, "enable", (575, 515))
    wire([(650, 570), (700, 570), (700, 210), (475, 210), (475, 184)], SAFE, dashed=True)
    text(712, 500, "holds the", 11.5, 600, fill=SAFE)
    text(712, 516, "contactor closed", 11.5, 600, fill=SAFE)

    for i, (colour, label) in enumerate(
        [(POWER, "battery voltage"), (LOW, "5 V"), (DATA, "data"), (SAFE, "safety circuit")]
    ):
        x = 720 + i * 118
        parts.append(f'<path d="M{x} 640h22" stroke="{colour}" stroke-width="3"/>')
        text(x + 27, 644, label, 12)
    text(
        40,
        644,
        "Pressing the emergency stop removes motor power by itself, without any software.",
        13,
        600,
        fill=SAFE,
    )
    text(40, 666, "A proposal. Not built or tested.", 13, fill=GREY)

    OUT.mkdir(exist_ok=True)
    (OUT / "wiring.svg").write_text("\n".join([*parts, "</svg>"]) + "\n")


if __name__ == "__main__":
    wiring()
    print(f"wrote wiring.svg to {OUT}")
