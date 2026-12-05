"""Concept dimensions of a full-size site next to a data centre, in metres.

These are planning assumptions, not engineered values. They are shared by the drawings
(draw.py) and quoted in docs/site-concept.md; `python draw.py` prints the derived figures.
"""

# ---- grow tray: the unit that moves through the site
TRAY_L, TRAY_D = 2.4, 1.2  # length along the aisle, depth into the rack
TRAY_SITES = 72  # 6 channels of 12 plant sites

# ---- rack module: two racks facing one crane aisle
LEVELS = 12
LEVEL_PITCH = 0.5  # same tier spacing as the prototype shelf
FIRST_LEVEL = 0.8  # height of the lowest tray above the floor
POSITIONS = 12  # trays along the aisle, per level and side
POSITION_PITCH = 2.5
RACK_D = 1.3
AISLE_W = 1.5
WORK_CELL_L = 4.0  # transfer station and work cell at the end of the aisle
HALL_H = 7.5

MODULE_W = 2 * RACK_D + AISLE_W
RACK_L = POSITIONS * POSITION_PITCH
MODULE_L = RACK_L + WORK_CELL_L
MODULE_TRAYS = 2 * LEVELS * POSITIONS
MODULE_SITES = MODULE_TRAYS * TRAY_SITES
MODULE_FLOOR = MODULE_W * MODULE_L
MODULE_CANOPY = MODULE_TRAYS * TRAY_L * TRAY_D

# ---- example site plan (x to the east, y to the south)
DATA_CENTRE = (90, 50, 60, 40)  # x, y, width, depth
RACK_HALL_WEST = (70, 50, 20, 40)
RACK_HALL_EAST = (150, 50, 20, 40)
GLASSHOUSE = (70, 90, 100, 35)
NURSERY = (70, 30, 30, 20)
KITCHEN = (100, 30, 40, 20)
RECOVERY = (140, 30, 30, 20)
MODULES_PER_HALL = 4

# ---- service corridor: warm, indoors, for carriers with crates (x, y, width, depth)
CORRIDOR_W = 3.0  # two carriers pass, and a person can walk beside them
# It runs inside the buildings' outline: nothing sticks out of the 100 m block.
SPINE = (70, 47, 100, CORRIDOR_W)  # along the south side of the service buildings
SIDE_WEST = (70, 50, CORRIDOR_W, 40)  # inside each rack hall, along its outer wall
SIDE_EAST = (167, 50, CORRIDOR_W, 40)


def rack_zone(hall):
    """The part of a rack hall left for racks beside its side corridor: (x, width)."""
    x, _, w, _ = hall
    west = x == RACK_HALL_WEST[0]
    return (x + CORRIDOR_W if west else x), w - CORRIDOR_W


# ---- transfer car: one crane serves several aisles
TRANSFER_LANE_W = 4.4  # lane across the back ends of the aisles, as wide as a crane is long
CRANE_L = 3.5  # the crane's base along the aisle, between its two masts and beyond
CRANES_PER_HALL = 2  # for four aisles: either crane can reach every aisle
CAR_GAUGE = 3.0  # between the two rails the car runs on

# ---- glasshouse bay with high-wire crops
ROW_PITCH = 1.6
WIRE_H = 4.5
GUTTER_H = 1.0
GLASSHOUSE_H = 6.5

# ---- building heights for the 3D model
DATA_CENTRE_H = 12.0
RACK_HALL_H = HALL_H + 1.0  # clear height plus roof structure
SERVICE_H = 6.0
EAVE_H = 5.3  # glasshouse gutter height; GLASSHOUSE_H is the ridge
ROOF_SPAN = 4.0  # width of one glasshouse roof gable

# ---- glasshouse bay: pipe rails and trolley robots
PIPE_D = 0.051  # heating pipe that doubles as a rail
PIPE_GAUGE = 0.55  # distance between the two pipes of a path, centre to centre
PIPE_H = 0.12  # height of the pipe centre above the floor
BAY_ROWS = 5
BAY_LEN = 12.0  # length of crop row shown in the detailed model
PATH_W = 3.0  # concrete path across the row ends
PLANT_SPACING = 0.5

# ---- overhead guide rail above every glasshouse path: nothing on the pipe rail can tip over
GUIDE_H = 2.9  # underside of the guide channel above the floor: over heads, over the v0 mast
GUIDE_W = 0.06  # inside width of the channel; the roller on the machine is a little narrower
GUIDE_HANGER_PITCH = 2.0
