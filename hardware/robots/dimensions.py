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

# ---- lifter: a base with a mast and forks, for a tray bay three levels high
MAST_H = 2.2
FORK_L = 0.65

# ---- rail trolley, as in the glasshouse model
TROLLEY_L = 1.10
TROLLEY_LIFT = 1.9

# ---- delivery rover
ROVER_L, ROVER_H = 0.70, 0.45
ROVER_WHEEL_D = 0.20
