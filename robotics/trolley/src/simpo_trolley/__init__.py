"""Logic for the glasshouse rail trolley, independent of ROS and of any hardware.

The trolley rides on the pair of heating pipes between two crop rows and carries a mast. On
the concrete path it drives like a Carrier, from `simpo_carrier`; its mast is the Lifter's,
from `simpo_lifter`. This package adds driving along the rail, where the only question is
how far along it is, and the plan for photographing a row of plants from top to bottom.
"""

from simpo_trolley.geometry import ON_FLOOR, ON_RAIL
from simpo_trolley.rail import RailDrive

__all__ = ["ON_FLOOR", "ON_RAIL", "RailDrive"]
