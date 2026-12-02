"""Lift logic for the Lifter robot, independent of ROS and of any hardware.

The Lifter is a Carrier drive base with a mast, so driving comes from `simpo_carrier`. This
package adds the lift axis, the rule for how fast the robot may drive with its forks raised,
and the sequences that pick up and put down a tray.
"""

from simpo_lifter.geometry import LIFTER
from simpo_lifter.lift import Lift, LiftMotor
from simpo_lifter.stability import Stability

__all__ = ["LIFTER", "Lift", "LiftMotor", "Stability"]
