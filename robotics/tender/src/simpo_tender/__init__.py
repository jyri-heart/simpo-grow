"""Arm and pot-handling logic for the Tender robot, independent of ROS and of any hardware.

The Tender is a Carrier drive base with a lift column and a small arm on the column's
carriage. Driving comes from `simpo_carrier` and the column from `simpo_lifter`; this package
adds the arm's geometry, what it can reach, and the sequences that move a plant pot between
a growing channel and the rack the robot carries.
"""

from simpo_tender.arm import ARM, Arm
from simpo_tender.geometry import TENDER

__all__ = ["ARM", "TENDER", "Arm"]
