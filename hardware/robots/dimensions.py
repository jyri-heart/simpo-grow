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

# ---- tender: a base with an arm
COLUMN_H = 0.45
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
