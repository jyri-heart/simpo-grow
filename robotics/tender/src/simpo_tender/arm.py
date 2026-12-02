"""Geometry of the arm: where the gripper is for given joint angles, and the reverse.

The arm is treated as a turntable carrying a shoulder, an elbow and a wrist that all bend in
one vertical plane. Positions are given in that plane as a distance out from the turntable's
axis and a height above the surface the arm stands on.

THE LINK LENGTHS ARE PLACEHOLDERS. They are rough values for a small arm of the SO-101's
size, written down without the arm at hand. Measure the arm you build and change them here;
every reach figure in the project follows from these numbers.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Joints:
    """Joint angles in radians. Shoulder is measured up from horizontal; elbow and wrist are
    measured from the link before them, and are negative when they bend downwards."""

    shoulder: float
    elbow: float
    wrist: float

    @property
    def pitch(self) -> float:
        """The angle of the gripper above horizontal."""
        return self.shoulder + self.elbow + self.wrist


@dataclass(frozen=True)
class Arm:
    shoulder_height: float = 0.12  # shoulder axis above the surface the arm stands on
    upper: float = 0.116  # shoulder to elbow
    fore: float = 0.135  # elbow to wrist
    hand: float = 0.15  # wrist to the point between the fingertips
    shoulder_range: tuple[float, float] = (math.radians(-45), math.radians(135))
    elbow_range: tuple[float, float] = (math.radians(-150), 0.0)
    wrist_range: tuple[float, float] = (math.radians(-100), math.radians(100))
    # How far the arm is allowed to straighten. A nearly straight arm sags and has little
    # strength left, so plans keep the elbow bent.
    working_stretch: float = 0.80

    @property
    def working_reach(self) -> float:
        """How far out the gripper gets with the hand level, at shoulder height."""
        return self.working_stretch * (self.upper + self.fore) + self.hand

    def position(self, joints: Joints) -> tuple[float, float]:
        """Distance out and height of the point between the fingertips."""
        a, ab, p = joints.shoulder, joints.shoulder + joints.elbow, joints.pitch
        out = self.upper * math.cos(a) + self.fore * math.cos(ab) + self.hand * math.cos(p)
        up = self.upper * math.sin(a) + self.fore * math.sin(ab) + self.hand * math.sin(p)
        return out, self.shoulder_height + up

    def joints_for(self, out: float, height: float, pitch: float = 0.0) -> Joints | None:
        """Joint angles that put the fingertips there with the hand at that pitch.

        Returns None if the point is out of reach or a joint would pass its limit. Of the
        two ways to bend the elbow it always chooses elbow up.
        """
        wrist_out = out - self.hand * math.cos(pitch)
        wrist_up = height - self.shoulder_height - self.hand * math.sin(pitch)
        distance = math.hypot(wrist_out, wrist_up)
        if distance > self.working_stretch * (self.upper + self.fore):
            return None
        cos_elbow = (distance**2 - self.upper**2 - self.fore**2) / (2 * self.upper * self.fore)
        if cos_elbow < -1:
            return None  # closer in than the arm can fold
        elbow = -math.acos(cos_elbow)
        shoulder = math.atan2(wrist_up, wrist_out) - math.atan2(
            self.fore * math.sin(elbow), self.upper + self.fore * math.cos(elbow)
        )
        joints = Joints(shoulder, elbow, pitch - shoulder - elbow)
        for angle, (low, high) in (
            (joints.shoulder, self.shoulder_range),
            (joints.elbow, self.elbow_range),
            (joints.wrist, self.wrist_range),
        ):
            if not low - 1e-9 <= angle <= high + 1e-9:
                return None
        return joints


ARM = Arm()
