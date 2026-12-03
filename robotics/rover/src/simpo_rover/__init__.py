"""Delivery rover: what the rules allow, what slopes and cold do to it, and handing over food.

Plain Python with no ROS dependency, so it runs and is tested on any computer. Driving along
a path comes from the Carrier's package; this one covers what is particular to a robot that
carries food outdoors.
"""

from simpo_rover.geometry import ROVER
from simpo_rover.thermal import THERMOBOX

__all__ = ["ROVER", "THERMOBOX"]
