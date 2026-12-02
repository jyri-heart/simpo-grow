"""Concept dimensions of the robot family, in metres.

Planning assumptions for a rough design, not engineered values. Shared by draw.py and quoted
in docs/robots.md.
"""

# ---- drive base: the module every wheeled robot is built on
BASE_L, BASE_W, BASE_H = 0.60, 0.45, 0.17
WHEEL_D = 0.165  # hoverboard hub motor, a common size
CASTER_D = 0.075
GROUND_CLEARANCE = 0.10  # under the frame; set by the wheel axle clamps and the casters
DECK_H = GROUND_CLEARANCE + BASE_H  # height of the tool interface on top of the base

# ---- tender: a base with a lift column and a small arm on the column's carriage
COLUMN_H = 1.25
TENDER_ARM_X, TENDER_ARM_Y = 0.01, 0.12  # the arm's turntable axis, from the base's centre
TENDER_ARM_MIN, TENDER_ARM_MAX = 0.42, 1.36  # height of the plate the arm stands on
SMALL_ARM = (0.12, 0.116, 0.135, 0.15)  # shoulder height, upper arm, forearm, hand. Placeholders
RACK_PANS = (-35, -60, 205)  # where the carried pots sit around the arm, degrees
RACK_OUT = 0.345  # centre of a carried pot from the arm's axis
REAR_STOP_X = -0.27  # anti-tip wheel behind the drive axle

# ---- arm of the rail trolley, as first sketched: longer than any open design found so far
ARM_UPPER, ARM_FORE = 0.40, 0.35

# ---- lifter: a base on straddle legs with a mast and forks, for a tray bay three levels high
MAST_H = 1.85  # length of the mast uprights; the robot is 1.95 m tall and passes a door
FORK_L = 0.645
FORK_MIN, FORK_MAX = 0.08, 1.62  # height of the forks' top surface above the floor
LEG_L = 0.60  # legs reach this far ahead of the base, under the load
LEG_INNER_W = 0.60  # clear width between the legs: a Carrier or a tray fits between them
LEG_CASTER_D = 0.05
LIFTER_TRAY_L, LIFTER_TRAY_W = 0.50, 0.38

# ---- rail trolley, as in the glasshouse model
TROLLEY_L = 1.10
TROLLEY_LIFT = 1.9

# ---- delivery rover
ROVER_L, ROVER_H = 0.70, 0.45
ROVER_WHEEL_D = 0.20
