"""Design dimensions of the prototype shelf, in centimetres.

Shared by the 2D drawings (draw.py) and the 3D model (model.py).
"""

SHELF_W, SHELF_D = 90, 45
DECKS = {"bottom": 10, "tier1": 70, "tier2": 120, "top": 170}
POST_TOP = 180
CHANNEL_LEN, CHANNEL_W, CHANNEL_H = 100, 10, 5
CHANNEL_DROP = 2.5  # fall over the channel length, about 1:40
CHANNEL_LIFT = 6  # height of the high end above its deck
CHANNEL_OVERHANG = 5  # channel length beyond each end of the shelf
SUPPORT_X = (10, 80)  # where the channel supports stand, measured from the left end of the shelf
RES_W, RES_D, RES_H = 60, 40, 32
ENVELOPE_W, ENVELOPE_D, ENVELOPE_H = 110, 50, 200
AISLE = 80
SITES = 6
