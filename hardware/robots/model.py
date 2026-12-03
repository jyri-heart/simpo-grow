"""Build the 3D models of the robot family.

    uv run --group cad python hardware/robots/model.py

Writes one GLB and one STEP file per robot to `models/`, and `models/family.glb` with all
five standing in a row beside a person.

Dimensions come from dimensions.py, in metres; the models are in millimetres. Each robot
faces +X and stands on the floor at z = 0. This is a rough concept in three dimensions:
shapes are simplified, nothing is engineered, and no part here is ready to print.
"""

import math
from pathlib import Path

import cadquery as cq

import dimensions as d

OUT = Path(__file__).parent / "models"
MM = 1000  # millimetres per metre

# One colour per shared module, as in the family drawing.
COLOURS = {
    "frame": (0.62, 0.66, 0.71),  # aluminium profile and plates
    "drive": (0.16, 0.20, 0.27),  # wheels, motors, bumpers
    "power": (0.17, 0.54, 0.24),
    "brain": (0.18, 0.50, 0.84),
    "tool": (0.94, 0.71, 0.16),  # tool interface
    "printed": (0.91, 0.35, 0.05),
    "body": (0.95, 0.95, 0.93),  # trays, crates, covers
    "crop": (0.25, 0.57, 0.26),
    "fruit": (0.85, 0.20, 0.14),
    "stop": (0.80, 0.10, 0.10),  # emergency stop
    "rail": (0.85, 0.28, 0.06),
    "person": (0.36, 0.39, 0.45),
}

PROFILE = 0.03  # side of the square aluminium profile
BASE_TOP = d.GROUND_CLEARANCE + d.BASE_H
DECK_T = 0.006
DECK_TOP = BASE_TOP + DECK_T
WHEEL_W = 0.045


def box(x, y, z, w, depth, h):
    """A box with its lowest corner at (x, y, z); sizes along X, Y and Z, in metres."""
    return cq.Solid.makeBox(w * MM, depth * MM, h * MM, cq.Vector(x * MM, y * MM, z * MM))


def cbox(x, y, z, w, depth, h):
    """A box centred on (x, y) with its underside at z."""
    return box(x - w / 2, y - depth / 2, z, w, depth, h)


def rod(start, end, diameter):
    """A solid cylinder between two points, in metres."""
    a = cq.Vector(*(v * MM for v in start))
    b = cq.Vector(*(v * MM for v in end))
    return cq.Solid.makeCylinder(diameter * MM / 2, (b - a).Length, a, b - a)


def ball(centre, diameter):
    return cq.Solid.makeSphere(
        diameter * MM / 2, cq.Vector(*(v * MM for v in centre)), angleDegrees1=-90
    )


class Parts(dict):
    """Solids grouped by module colour."""

    def add(self, colour, *solids):
        self.setdefault(colour, []).extend(solids)
        return self

    def merge(self, other):
        for colour, solids in other.items():
            self.add(colour, *solids)
        return self

    def moved(self, dx, dy=0.0, dz=0.0):
        offset = cq.Vector(dx * MM, dy * MM, dz * MM)
        return Parts(
            {colour: [s.translate(offset) for s in solids] for colour, solids in self.items()}
        )

    def assembly(self, name):
        assembly = cq.Assembly(name=name)
        for colour, solids in self.items():
            shape = cq.Workplane("XY").add(cq.Compound.makeCompound(solids))
            assembly.add(shape, name=f"{name}_{colour}", color=cq.Color(*COLOURS[colour]))
        return assembly


def wheel(x, y, diameter, width=WHEEL_W):
    """A wheel with its axle along Y, standing on the floor."""
    z = diameter / 2
    tyre = rod((x, y - width / 2, z), (x, y + width / 2, z), diameter)
    hub = rod((x, y - width / 2 - 0.004, z), (x, y + width / 2 + 0.004, z), diameter * 0.45)
    return tyre, hub


def drive_base(front_casters=True):
    """The shared drive base: profile frame, two hub-motor wheels, two casters and the modules.

    It is left without side panels so the modules can be seen. The Lifter carries its casters
    on its legs instead, and has no front bumper.
    """
    p = Parts()
    half_l, half_w = d.BASE_L / 2, d.BASE_W / 2
    low, high = d.GROUND_CLEARANCE, BASE_TOP - PROFILE
    for z in (low, high):
        for y in (-half_w, half_w - PROFILE):
            p.add("frame", box(-half_l, y, z, d.BASE_L, PROFILE, PROFILE))
        for x in (-half_l, half_l - PROFILE):
            p.add("frame", box(x, -half_w, z, PROFILE, d.BASE_W, PROFILE))
    for x in (-half_l, half_l - PROFILE):
        for y in (-half_w, half_w - PROFILE):
            p.add("frame", box(x, y, low, PROFILE, PROFILE, d.BASE_H))
            p.add(
                "printed",
                box(x - 0.004, y - 0.004, low - 0.004, PROFILE + 0.008, PROFILE + 0.008, 0.02),
            )
            p.add(
                "printed",
                box(x - 0.004, y - 0.004, BASE_TOP - 0.016, PROFILE + 0.008, PROFILE + 0.008, 0.02),
            )
    p.add("frame", cbox(0, 0, low, d.BASE_L - 0.06, d.BASE_W - 0.06, 0.004))  # floor plate
    p.add("frame", cbox(0, 0, BASE_TOP, d.BASE_L, d.BASE_W, DECK_T))  # deck plate

    drive_x = -0.14
    caster_x = 0.2
    if front_casters:  # the rail they hang from
        p.add("frame", box(caster_x - PROFILE / 2, -half_w, low, PROFILE, d.BASE_W, PROFILE))
    for side in (-1, 1):
        y = side * (half_w + WHEEL_W / 2 + 0.008)
        tyre, hub = wheel(drive_x, y, d.WHEEL_D)
        p.add("drive", tyre)
        p.add("frame", hub)
        # The axle clamp hangs under the lower side rail and grips the motor's axle stub.
        rail_y = side * (half_w - PROFILE / 2)
        p.add("printed", cbox(drive_x, rail_y, low - 0.04, 0.07, 0.034, 0.04))
        if not front_casters:
            continue
        caster_y = side * 0.14
        tyre, hub = wheel(caster_x, caster_y, d.CASTER_D, 0.025)
        p.add("drive", tyre)
        p.add(
            "printed",
            cbox(caster_x, caster_y, d.CASTER_D - 0.012, 0.06, 0.05, low - d.CASTER_D + 0.012),
        )
    if front_casters:
        p.add(
            "drive", box(half_l, -half_w + 0.02, low + 0.03, 0.015, d.BASE_W - 0.04, 0.06)
        )  # bumper

    p.add("power", cbox(-0.02, 0, low + 0.004, 0.22, 0.16, 0.11))
    p.add("tool", box(-half_l - 0.004, -0.06, low + 0.06, 0.008, 0.03, 0.03))  # charging contacts
    p.add("tool", box(-half_l - 0.004, 0.03, low + 0.06, 0.008, 0.03, 0.03))
    p.add("brain", cbox(0.18, 0.08, low + 0.02, 0.09, 0.06, 0.03))  # computer
    p.add("brain", cbox(0.18, -0.08, low + 0.02, 0.07, 0.05, 0.03))  # motor and safety controller
    p.add("printed", cbox(0.18, 0, low + 0.004, 0.11, 0.24, 0.016))  # electronics plate
    p.add("brain", rod((0.24, 0, DECK_TOP), (0.24, 0, DECK_TOP + 0.045), 0.075))  # lidar
    p.add("brain", box(half_l - 0.01, -0.03, high - 0.03, 0.025, 0.06, 0.03))  # front camera
    p.add("stop", rod((-0.24, 0.16, DECK_TOP), (-0.24, 0.16, DECK_TOP + 0.03), 0.04))
    p.add("tool", cbox(-0.02, 0, DECK_TOP, 0.18, 0.18, 0.012))  # tool interface
    return p


def tray_with_crop(x, y, z, length=0.5, width=0.38):
    p = Parts()
    p.add("body", cbox(x, y, z, length, width, 0.06))
    p.add("crop", cbox(x, y, z + 0.06, length - 0.04, width - 0.04, 0.08))
    return p


def arm(x, y, z, reach=1):
    """A small printed arm standing on (x, y, z), reaching towards +X or -X."""
    p = Parts()
    shoulder = (x, y, z + 0.1)
    elbow = (x - reach * 0.12, y, shoulder[2] + d.ARM_UPPER * 0.9)
    wrist = (elbow[0] + reach * d.ARM_FORE * 0.95, y, elbow[2] + 0.02)
    p.add("printed", rod((x, y, z), (x, y, z + 0.06), 0.13))  # turntable
    p.add("printed", rod((x, y, z + 0.06), shoulder, 0.09))
    p.add("printed", rod(shoulder, elbow, 0.06), rod(elbow, wrist, 0.05))
    for joint, size in ((shoulder, 0.1), (elbow, 0.085), (wrist, 0.07)):
        p.add("frame", ball(joint, size))
    palm = (wrist[0] + reach * 0.05, y, wrist[2])
    p.add("printed", rod(wrist, palm, 0.04))
    for finger_y in (-0.03, 0.03):
        p.add(
            "drive",
            rod(
                (palm[0], y + finger_y, palm[2]),
                (palm[0] + reach * 0.08, y + finger_y * 0.6, palm[2]),
                0.015,
            ),
        )
    p.add("brain", cbox(wrist[0], y, wrist[2] + 0.04, 0.05, 0.04, 0.03))  # wrist camera
    return p


def carrier():
    p = drive_base()
    top = DECK_TOP + 0.012
    for y in (-0.2, 0.2 - 0.015):  # printed rails that locate a tray on the deck
        p.add("printed", box(-0.27, y, top, 0.54, 0.015, 0.03))
    return p.merge(tray_with_crop(0.0, 0, top + 0.002))


def small_arm(x, y, z, out, up, pan_deg):
    """The small arm standing on (x, y, z) with its fingertips `out` from its axis and `up`."""
    sh, l1, l2, hand = d.SMALL_ARM
    pan = math.radians(pan_deg)
    wx, wz = out - hand, up - sh
    dist = math.hypot(wx, wz)
    elbow = -math.acos((dist**2 - l1**2 - l2**2) / (2 * l1 * l2))
    shoulder = math.atan2(wz, wx) - math.atan2(l2 * math.sin(elbow), l1 + l2 * math.cos(elbow))

    def at(r, h):
        return (x + r * math.cos(pan), y + r * math.sin(pan), z + h)

    s = at(0, sh)
    e = at(l1 * math.cos(shoulder), sh + l1 * math.sin(shoulder))
    w = at(wx, up)
    tip = at(out - 0.05, up)
    p = Parts()
    p.add("printed", rod((x, y, z), (x, y, z + 0.05), 0.09))  # turntable
    p.add("printed", rod((x, y, z + 0.05), s, 0.05), rod(s, e, 0.04), rod(e, w, 0.035))
    for joint, size in ((s, 0.06), (e, 0.05), (w, 0.045)):
        p.add("frame", ball(joint, size))
    p.add("printed", rod(w, tip, 0.03))
    side = (-math.sin(pan), math.cos(pan))
    for sgn in (-1, 1):
        a = (tip[0] + sgn * 0.02 * side[0], tip[1] + sgn * 0.02 * side[1], tip[2])
        b = (
            at(out, up)[0] + sgn * 0.008 * side[0],
            at(out, up)[1] + sgn * 0.008 * side[1],
            tip[2],
        )
        p.add("drive", rod(a, b, 0.01))
    p.add("brain", cbox(w[0], w[1], w[2] + 0.025, 0.035, 0.035, 0.025))  # wrist camera
    return p


def pot(x, y, z_tab, pan_deg, plant=True):
    """A net pot in its collar: the collar's tab stands at `z_tab` on the side facing `pan`."""
    pan = math.radians(pan_deg)
    p = Parts()
    seat_z = z_tab - 0.035
    p.add("body", rod((x, y, seat_z - 0.05), (x, y, seat_z + 0.004), 0.05))
    tab = (x - 0.045 * math.cos(pan), y - 0.045 * math.sin(pan))
    p.add("printed", rod((x, y, seat_z + 0.004), (x, y, seat_z + 0.008), 0.064))
    p.add("printed", rod((*tab, seat_z + 0.004), (*tab, z_tab + 0.015), 0.012))
    if plant:
        p.add("crop", ball((x, y, seat_z + 0.05), 0.09))
    return p


def tender(arm_height=0.78):
    """The Tender, with the plate its arm stands on at the given height above the floor.

    See hardware/robots/tender/README.md for the design this follows.
    """
    p = drive_base()
    low, top = d.GROUND_CLEARANCE, DECK_TOP + 0.012
    col_x, h = -0.02, arm_height

    # An anti-tip wheel under the rear rail, just clear of the floor.
    tyre, _ = wheel(d.REAR_STOP_X, 0, 0.04, 0.02)
    p.add("drive", tyre.translate(cq.Vector(0, 0, 5)))
    p.add("printed", cbox(d.REAR_STOP_X, 0, 0.045, 0.06, 0.04, low - 0.045))

    # Column: one upright in a printed foot on the tool interface, with the lift drive beside it.
    p.add("printed", cbox(col_x, 0, top, 0.18, 0.18, 0.008))
    p.add("printed", cbox(col_x, 0, top + 0.008, 0.036, 0.056, 0.045))
    p.add("frame", cbox(col_x, 0, top + 0.008, 0.02, 0.04, d.COLUMN_H))
    col_top = top + 0.008 + d.COLUMN_H
    belt_x, pulley_z, idler_z = col_x - 0.045, top + 0.07, col_top - 0.03
    p.add("drive", cbox(col_x - 0.075, 0.03, top + 0.008, 0.07, 0.07, 0.08))  # gearbox
    p.add("drive", cbox(col_x - 0.075, 0.03, top + 0.088, 0.057, 0.057, 0.076))  # stepper motor
    p.add("frame", rod((belt_x, -0.03, pulley_z), (belt_x, 0.0, pulley_z), 0.032))
    p.add("frame", rod((belt_x, -0.027, idler_z), (belt_x, -0.003, idler_z), 0.032))
    p.add("printed", cbox(col_x - 0.02, -0.015, col_top, 0.07, 0.04, 0.006))  # idler bracket
    for x in (belt_x - 0.016, belt_x + 0.016):
        p.add("drive", cbox(x, -0.015, pulley_z, 0.002, 0.015, idler_z - pulley_z))

    # Carriage: two printed plates with four wheels between them, a boom, and the arm's plate.
    for x in (col_x - 0.0175, col_x + 0.0115):
        p.add("printed", box(x, -0.05, h - 0.12, 0.006, 0.10, 0.13))
    for y in (-0.03, 0.03):
        for z in (h - 0.10, h - 0.01):
            p.add("drive", rod((col_x - 0.0055, y, z), (col_x + 0.0055, y, z), 0.024))
    p.add("printed", cbox(belt_x + 0.016, -0.015, h - 0.07, 0.012, 0.036, 0.04))  # belt clamp
    boom_x = col_x + 0.0175
    p.add("frame", box(boom_x, -0.05, h - 0.026, 0.02, d.TENDER_ARM_Y + 0.10, 0.02))
    ax, ay = d.TENDER_ARM_X, d.TENDER_ARM_Y
    p.add("printed", cbox(ax, ay, h - 0.006, 0.11, 0.11, 0.006))

    # Rack: a spoke and a seat for each carried pot.
    for i, pan_deg in enumerate(d.RACK_PANS):
        pan = math.radians(pan_deg)
        px, py = ax + d.RACK_OUT * math.cos(pan), ay + d.RACK_OUT * math.sin(pan)
        inner = (ax + 0.05 * math.cos(pan), ay + 0.05 * math.sin(pan), h - 0.016)
        outer = (
            ax + (d.RACK_OUT - 0.04) * math.cos(pan),
            ay + (d.RACK_OUT - 0.04) * math.sin(pan),
            h - 0.016,
        )
        p.add("frame", rod(inner, outer, 0.02))
        p.add("printed", rod((px, py, h - 0.03), (px, py, h + 0.045), 0.078))
        if i != 1:  # one seat is left empty, to show it
            p.merge(pot(px, py, h + 0.08, pan_deg))
    # The arm reaches out to the left, towards a pot in a channel beside the robot.
    return p.merge(small_arm(ax, ay, h, 0.30, 0.09, 90))


def lifter(fork_height=1.03):
    """The Lifter, with its forks' top surface at the given height above the floor.

    See hardware/robots/lifter/README.md for the design this follows.
    """
    p = drive_base(front_casters=False)
    front, low = d.BASE_L / 2, d.GROUND_CLEARANCE
    leg_z = low - PROFILE  # the legs hang under the frame, so the forks can come down low

    # Straddle legs: a beam under the front rail, two legs reaching under the load, and the
    # casters at their tips. A tray, or a Carrier, fits between the legs.
    leg_y = d.LEG_INNER_W / 2
    p.add(
        "frame",
        box(front - PROFILE, -leg_y - PROFILE, leg_z, PROFILE, d.LEG_INNER_W + 0.06, PROFILE),
    )
    for side in (-1, 1):
        y = leg_y if side > 0 else -leg_y - PROFILE
        p.add("frame", box(front, y, leg_z, d.LEG_L, PROFILE, PROFILE))
        p.add("frame", box(front, y, leg_z + PROFILE, 0.09, PROFILE, 0.004))  # joining plate
        caster_x, caster_y = front + d.LEG_L - 0.03, side * (leg_y + PROFILE / 2)
        tyre, hub = wheel(caster_x, caster_y, d.LEG_CASTER_D, 0.02)
        p.add("drive", tyre)
        p.add(
            "printed", cbox(caster_x, caster_y, d.LEG_CASTER_D, 0.07, 0.05, leg_z - d.LEG_CASTER_D)
        )

    # Mast: two uprights standing 30 mm ahead of the base, so the carriage wheels can pass
    # behind them. They are held by brackets on their inner faces and by two braces.
    mast_x, mast_y, mast_top = front + 0.03, 0.12, low + d.MAST_H
    for side in (-1, 1):
        y = side * mast_y
        p.add("frame", cbox(mast_x + 0.02, y, low, 0.04, 0.02, d.MAST_H))
        for z in (low, BASE_TOP - PROFILE):
            p.add("frame", cbox(front + 0.035, side * (mast_y - 0.02), z, 0.07, 0.02, PROFILE))
        p.add("frame", rod((mast_x + 0.02, y, 0.95), (-front + 0.015, side * 0.21, DECK_TOP), 0.03))
    for z in (low, mast_top - 0.02):  # foot bar and top bar between the uprights
        p.add("frame", cbox(mast_x + 0.02, 0, z, 0.04, 2 * mast_y - 0.02, 0.02))

    # Lift drive, kept low: a stepper on a worm gearbox turns a belt that runs up to an idler.
    belt_x, pulley_z, idler_z = mast_x + 0.02, 0.17, mast_top - 0.06
    p.add("printed", cbox(belt_x, 0.06, low + 0.02, 0.09, 0.1, 0.006))  # motor plate
    p.add("drive", cbox(belt_x, 0.065, low + 0.03, 0.07, 0.07, 0.08))  # gearbox
    p.add("drive", cbox(belt_x, 0.065, low + 0.11, 0.057, 0.057, 0.076))  # stepper motor
    p.add("frame", rod((belt_x, -0.012, pulley_z), (belt_x, 0.03, pulley_z), 0.032))
    p.add("frame", rod((belt_x, -0.012, idler_z), (belt_x, 0.012, idler_z), 0.032))
    p.add("printed", cbox(belt_x, 0, idler_z - 0.02, 0.04, 0.036, 0.04))  # idler bracket
    for x in (belt_x - 0.016, belt_x + 0.016):
        p.add("drive", cbox(x, 0, pulley_z, 0.002, 0.015, idler_z - pulley_z))
    p.add(
        "brain", cbox(-0.12, 0, DECK_TOP, 0.12, 0.08, 0.035)
    )  # stepper driver and lift controller

    # Carriage: two printed side plates with four wheels each, joined by two crossbars.
    h = fork_height
    for side in (-1, 1):
        plate_y = 0.137 if side > 0 else -0.145
        p.add("printed", box(front + 0.005, plate_y, h - 0.02, 0.125, 0.008, 0.215))
        for x in (mast_x - 0.01, mast_x + 0.05):
            for z in (h + 0.05, h + 0.18):
                y = side * mast_y
                p.add("drive", rod((x, y - 0.0055, z), (x, y + 0.0055, z), 0.024))
        fork_y = 0.145 if side > 0 else -0.165
        p.add("frame", box(front + 0.005, fork_y, h - 0.02, d.FORK_L, 0.02, 0.02))
    for z in (h + 0.02, h + 0.155):
        p.add("frame", box(front + 0.105, -0.137, z, 0.02, 0.274, 0.02))
    p.add("printed", cbox(belt_x + 0.03, 0, h + 0.15, 0.05, 0.036, 0.03))  # belt clamp
    tray_x = front + 0.12 + d.LIFTER_TRAY_L / 2
    return p.merge(tray_with_crop(tray_x, 0, h, d.LIFTER_TRAY_L, d.LIFTER_TRAY_W))


def rail_trolley(tool_height=1.6):
    """The rail trolley standing on a piece of pipe rail, with its tool plate at the given
    height above the floor as measured off the rail.

    See hardware/robots/rail-trolley/README.md for the design this follows.
    """
    p = Parts()  # built standing on the floor, then lifted onto the rail
    half_l, half_w = d.TROLLEY_L / 2, d.TROLLEY_W / 2
    low, high = d.GROUND_CLEARANCE, BASE_TOP - PROFILE
    for z in (low, high):
        for y in (-half_w, half_w - PROFILE):
            p.add("frame", box(-half_l, y, z, d.TROLLEY_L, PROFILE, PROFILE))
        for x in (-half_l, -PROFILE / 2, half_l - PROFILE):
            p.add("frame", box(x, -half_w, z, PROFILE, d.TROLLEY_W, PROFILE))
    for x in (-half_l, half_l - PROFILE):
        for y in (-half_w, half_w - PROFILE):
            p.add("frame", box(x, y, low, PROFILE, PROFILE, d.BASE_H))
    p.add("frame", cbox(0, 0, low, d.TROLLEY_L - 0.06, d.TROLLEY_W - 0.06, 0.004))
    p.add("frame", cbox(0, 0, BASE_TOP, d.TROLLEY_L, d.TROLLEY_W, DECK_T))

    # Rear axle: each hub motor's tyre drives on the floor; the drum bolted to its outer face
    # drives on the pipe, with a flange between the two to keep the trolley on the rail.
    half_gauge = d.PIPE_GAUGE / 2
    for side in (-1, 1):
        x, axle_z = d.TROLLEY_AXLE_X, d.WHEEL_D / 2
        tyre, hub = wheel(x, side * 0.215, d.WHEEL_D)
        p.add("drive", tyre)
        p.add("frame", hub)
        p.add("printed", rod((x, side * 0.24, axle_z), (x, side * 0.2475, axle_z), 0.13))
        p.add("printed", rod((x, side * 0.2475, axle_z), (x, side * 0.2975, axle_z), d.RAIL_DRUM_D))
        p.add("printed", cbox(x, side * (half_w - PROFILE / 2), low - 0.04, 0.07, 0.034, 0.04))
        # Front: a free roller on the pipe line, and a caster for the floor.
        x, roller_z = d.TROLLEY_ROLLER_X, d.WHEEL_D / 2 - d.RAIL_DRUM_D / 2 + d.RAIL_ROLLER_D / 2
        p.add("printed", rod((x, side * 0.24, roller_z), (x, side * 0.2475, roller_z), 0.11))
        p.add(
            "printed",
            rod((x, side * 0.2475, roller_z), (x, side * 0.295, roller_z), d.RAIL_ROLLER_D),
        )
        p.add("printed", cbox(x, side * 0.215, low - 0.075, 0.06, 0.04, 0.075))  # roller bracket
        tyre, hub = wheel(0.28, side * 0.12, d.CASTER_D, 0.025)
        p.add("drive", tyre)
        p.add(
            "printed",
            cbox(0.28, side * 0.12, d.CASTER_D - 0.012, 0.06, 0.05, low - d.CASTER_D + 0.012),
        )
    p.add(
        "frame", box(d.TROLLEY_ROLLER_X - PROFILE / 2, -0.25, low - PROFILE, PROFILE, 0.5, PROFILE)
    )
    p.add(
        "frame", box(0.28 - PROFILE / 2, -half_w, low, PROFILE, d.TROLLEY_W, PROFILE)
    )  # caster rail

    p.add("power", cbox(-0.27, 0, low + 0.004, 0.26, 0.16, 0.11))
    p.add("brain", cbox(0.42, 0.08, low + 0.02, 0.09, 0.06, 0.03))
    p.add("brain", cbox(0.42, -0.08, low + 0.02, 0.07, 0.05, 0.03))
    p.add("brain", rod((0.47, 0, DECK_TOP), (0.47, 0, DECK_TOP + 0.045), 0.075))  # lidar
    p.add("stop", rod((-0.47, 0.14, DECK_TOP), (-0.47, 0.14, DECK_TOP + 0.03), 0.04))
    for end in (-1, 1):  # end-of-rail switches: levers that reach ahead of the chassis
        p.add("printed", cbox(end * (half_l - 0.02), -0.12, low + 0.05, 0.04, 0.03, 0.03))
        p.add(
            "stop",
            rod(
                (end * half_l, -0.12, low + 0.065),
                (end * (half_l + 0.1), -0.12, low + 0.065),
                0.008,
            ),
        )

    # Mast: the Lifter's, taller, standing on the middle of the deck with four braces.
    mast_y, mast_top = 0.12, DECK_TOP + d.TROLLEY_MAST_H
    for side in (-1, 1):
        y = side * mast_y
        p.add("frame", cbox(0, y, DECK_TOP, 0.04, 0.02, d.TROLLEY_MAST_H))
        for end in (-1, 1):
            p.add(
                "frame",
                rod((0, y, 1.35), (end * (half_l - 0.03), side * (half_w - 0.015), DECK_TOP), 0.03),
            )
    for z in (DECK_TOP, mast_top - 0.02):
        p.add("frame", cbox(0, 0, z, 0.04, 2 * mast_y - 0.02, 0.02))
    pulley_z, idler_z = DECK_TOP + 0.07, mast_top - 0.06
    p.add("printed", cbox(-0.02, 0.06, DECK_TOP + 0.02, 0.09, 0.1, 0.006))
    p.add("drive", cbox(-0.02, 0.065, DECK_TOP + 0.03, 0.07, 0.07, 0.08))  # gearbox
    p.add("drive", cbox(-0.02, 0.065, DECK_TOP + 0.11, 0.057, 0.057, 0.076))  # stepper motor
    p.add("frame", rod((0, -0.012, pulley_z), (0, 0.03, pulley_z), 0.032))
    p.add("frame", rod((0, -0.012, idler_z), (0, 0.012, idler_z), 0.032))
    p.add("printed", cbox(0, 0, idler_z - 0.02, 0.04, 0.036, 0.04))
    for x in (-0.016, 0.016):
        p.add("drive", cbox(x, 0, pulley_z, 0.002, 0.015, idler_z - pulley_z))
    p.add("brain", cbox(-0.3, -0.1, DECK_TOP, 0.12, 0.08, 0.035))  # stepper driver, lift controller

    # Carriage, as on the Lifter, carrying a tool plate instead of forks.
    h = tool_height
    for side in (-1, 1):
        plate_y = 0.137 if side > 0 else -0.145
        p.add("printed", box(-0.035, plate_y, h - 0.2, 0.125, 0.008, 0.215))
        for x in (-0.03, 0.03):
            for z in (h - 0.15, h - 0.02):
                y = side * mast_y
                p.add("drive", rod((x, y - 0.0055, z), (x, y + 0.0055, z), 0.024))
    for z in (h - 0.18, h - 0.045):
        p.add("frame", box(0.065, -0.137, z, 0.02, 0.274, 0.02))
    p.add("printed", cbox(0.045, 0, h - 0.05, 0.05, 0.036, 0.03))  # belt clamp
    for y in (-0.07, 0.07):
        p.add("printed", box(0.085, y - 0.004, h - 0.18, 0.16, 0.008, 0.174))  # shelf bracket
    plate_x = 0.175
    p.add("tool", cbox(plate_x, 0, h - 0.006, 0.18, 0.18, 0.006))

    # The scouting head: a camera facing each row, each with a light.
    p.add("printed", cbox(plate_x, 0, h, 0.18, 0.18, 0.006))
    p.add("frame", cbox(plate_x, 0, h + 0.006, 0.02, 0.02, 0.14))
    p.add("printed", cbox(plate_x, 0, h + 0.146, 0.05, 0.21, 0.012))
    for side in (-1, 1):
        p.add("brain", cbox(plate_x, side * 0.09, h + 0.158, 0.035, 0.03, 0.035))
        p.add("tool", cbox(plate_x, side * 0.093, h + 0.2, 0.12, 0.012, 0.02))  # light bar

    p = p.moved(0, 0, d.RAIL_RISE)
    for side in (-1, 1):
        y = side * half_gauge
        p.add("rail", rod((-half_l - 0.4, y, d.PIPE_H), (half_l + 0.4, y, d.PIPE_H), d.PIPE_D))
    for x in (-0.75, 0, 0.75):
        p.add("frame", cbox(x, 0, 0, 0.04, d.PIPE_GAUGE + 0.16, d.PIPE_H - d.PIPE_D / 2))

    # Overhead guide: a channel hung above the path, open downwards, and a roller on a post
    # on the mast top that runs inside it. It carries no weight; it stops the trolley tipping.
    top = mast_top + d.RAIL_RISE
    wall, lip = 0.003, 0.05
    p.add("printed", cbox(0.015, 0, top, 0.07, 0.07, 0.008))  # guide mount on the top bar
    p.add("printed", rod((0.035, 0, top + 0.008), (0.035, 0, top + 0.014), 0.016))
    p.add("printed", rod((0.035, 0, top + 0.014), (0.035, 0, top + 0.044), d.GUIDE_ROLLER_D))
    for side in (-1, 1):
        y = side * (d.GUIDE_W / 2 + wall / 2)
        p.add("rail", cbox(0, y, d.GUIDE_H, d.TROLLEY_L + 0.8, wall, lip))
    p.add("rail", cbox(0, 0, d.GUIDE_H + lip, d.TROLLEY_L + 0.8, d.GUIDE_W + 2 * wall, wall))
    for x in (-0.7, 0.7):  # hangers to the glasshouse structure, cut short here
        p.add("frame", rod((x, 0, d.GUIDE_H + lip), (x, 0, d.GUIDE_H + lip + 0.25), 0.012))
    return p


def delivery_rover():
    """The delivery rover. See hardware/robots/delivery-rover/README.md for the design."""
    p = Parts()
    frame_l, frame_w = 0.66, 0.46
    half_l, half_w = frame_l / 2, frame_w / 2
    low = d.ROVER_RAIL_Z
    deck = low + PROFILE
    box_l, box_w, box_h = d.ROVER_BOX
    top = deck + 0.20  # the upper frame holds the box at about two thirds of its height
    for z in (low, top):
        for y in (-half_w, half_w - PROFILE):
            p.add("frame", box(-half_l, y, z, frame_l, PROFILE, PROFILE))
        for x in (-half_l, half_l - PROFILE):
            p.add("frame", box(x, -half_w, z, PROFILE, frame_w, PROFILE))
    for x in (-half_l, half_l - PROFILE):
        for y in (-half_w, half_w - PROFILE):
            p.add("frame", box(x, y, low, PROFILE, PROFILE, top - low))
    p.add("frame", cbox(0, 0, deck, frame_l - 0.06, frame_w - 0.06, 0.004))

    for side in (-1, 1):
        # Front: a driven wheel on a post that drops from the frame, and its parking brake.
        x, y = d.ROVER_DRIVE_X, side * 0.28
        tyre, hub = wheel(x, y, d.ROVER_WHEEL_D, 0.065)
        p.add("drive", tyre)
        p.add("frame", hub)
        post_y = side * (half_w - PROFILE / 2)
        p.add(
            "frame",
            cbox(
                x,
                post_y,
                d.ROVER_WHEEL_D / 2 - 0.02,
                PROFILE,
                PROFILE,
                low - d.ROVER_WHEEL_D / 2 + 0.02,
            ),
        )
        p.add(
            "printed", cbox(x, post_y, d.ROVER_WHEEL_D / 2 - 0.035, 0.07, 0.034, 0.04)
        )  # axle clamp
        p.add("printed", cbox(x - 0.15, y, 0.15, 0.03, 0.06, 0.05))  # brake shoe
        p.add("drive", rod((x - 0.165, y, 0.175), (x - 0.215, post_y, 0.2), 0.03))  # brake solenoid
        # Rear: a swivel caster.
        x, y = d.ROVER_CASTER_X, side * 0.19
        tyre, hub = wheel(x - 0.03, y, d.ROVER_CASTER_D, 0.045)
        p.add("drive", tyre)
        p.add("frame", hub)
        p.add(
            "frame", cbox(x, y, d.ROVER_CASTER_D - 0.01, 0.09, 0.07, low - d.ROVER_CASTER_D + 0.01)
        )
    p.add("frame", box(d.ROVER_CASTER_X - PROFILE / 2, -half_w, low, PROFILE, frame_w, PROFILE))

    p.add("power", cbox(0.19, 0, 0.105, 0.22, 0.16, 0.08))  # battery, slung under the deck
    p.add("brain", cbox(-0.03, 0.07, 0.125, 0.12, 0.09, 0.06))
    p.add("brain", cbox(-0.03, -0.07, 0.125, 0.10, 0.07, 0.06))

    # The insulated box, its lid, and the hinged frame that locks the lid down.
    p.add("body", cbox(0, 0, deck + 0.004, box_l, box_w, box_h - 0.06))
    lid_z = deck + 0.004 + box_h - 0.06
    p.add("body", cbox(0, 0, lid_z + 0.004, box_l, box_w, 0.056))
    lid_top = lid_z + 0.06
    for y in (-0.14, 0.14):
        p.add("frame", box(-half_l + 0.01, y - 0.01, lid_top, frame_l - 0.02, 0.02, 0.02))
    for side in (-1, 1):
        p.add(
            "printed",
            cbox(
                -half_l + 0.01,
                side * 0.14,
                top + PROFILE,
                0.04,
                0.05,
                lid_top - top - PROFILE + 0.02,
            ),
        )  # hinge
    p.add(
        "printed",
        cbox(half_l - 0.01, 0, top + PROFILE, 0.045, 0.09, lid_top - top - PROFILE + 0.02),
    )  # latch
    p.add("brain", cbox(half_l + 0.02, 0.13, top - 0.02, 0.02, 0.08, 0.11))  # keypad
    p.add("brain", cbox(half_l + 0.012, -0.1, top, 0.024, 0.1, 0.03))  # camera
    p.add(
        "stop",
        rod((-half_l + 0.06, 0.16, lid_top + 0.02), (-half_l + 0.06, 0.16, lid_top + 0.05), 0.04),
    )

    for end in (-1, 1):  # bumpers, lights and reflectors
        x = end * (half_l + 0.015)
        p.add("drive", cbox(x, 0, low - 0.01, 0.03, frame_w, 0.05))
        p.add(
            "body" if end > 0 else "stop",
            cbox(end * (half_l + 0.005), 0, top + 0.005, 0.012, 0.16, 0.02),
        )
    for y in (-half_w - 0.002, half_w + 0.002):
        p.add("tool", cbox(-0.12, y, top + 0.005, 0.1, 0.004, 0.02))  # side reflectors
    rod_x, rod_y = -half_l + 0.015, -half_w + 0.015
    p.add("printed", cbox(rod_x, rod_y, top + PROFILE, 0.03, 0.03, 0.04))
    p.add("frame", rod((rod_x, rod_y, top + PROFILE), (rod_x, rod_y, d.ROVER_FLAG_H), 0.008))
    p.add("printed", box(rod_x, rod_y - 0.002, d.ROVER_FLAG_H - 0.09, 0.12, 0.004, 0.08))  # flag
    p.add(
        "stop", rod((rod_x, rod_y, d.ROVER_FLAG_H), (rod_x, rod_y, d.ROVER_FLAG_H + 0.03), 0.03)
    )  # lamp
    return p


def person(x, y=0.0):
    return Parts().add("person", rod((x, y, 0), (x, y, 1.5), 0.36), ball((x, y, 1.66), 0.26))


ROBOTS = {
    "carrier": carrier,
    "tender": tender,
    "lifter": lifter,
    "rail-trolley": rail_trolley,
    "delivery-rover": delivery_rover,
}
FAMILY_SPACING = (0.0, 1.0, 2.05, 4.1, 5.6)  # where each robot stands in the line-up


def main():
    OUT.mkdir(exist_ok=True)
    family = Parts().add("frame", box(-0.7, -0.7, -0.02, 7.8, 1.4, 0.02))
    for (name, build), x in zip(ROBOTS.items(), FAMILY_SPACING, strict=True):
        parts = build()
        assembly = parts.assembly(name.replace("-", "_"))
        assembly.export(str(OUT / f"{name}.glb"), tolerance=0.3, angularTolerance=0.35)
        assembly.export(str(OUT / f"{name}.step"))
        size = assembly.toCompound().BoundingBox()
        print(f"{name:<16}{size.xlen / MM:.2f} x {size.ylen / MM:.2f} x {size.zlen / MM:.2f} m")
        family.merge(parts.moved(x))
    family.merge(person(6.6))
    family.assembly("family").export(str(OUT / "family.glb"), tolerance=0.3, angularTolerance=0.35)
    for file in sorted(OUT.iterdir()):
        print(f"{file.name}: {file.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
