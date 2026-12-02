"""Photographing a crop row: passes along the rail at a series of heights.

The trolley carries two cameras on its mast, one facing each row. It drives the length of
the rail at one height taking pictures as it goes, raises the mast, and drives back at the
next height. Both rows beside the path are covered in the same passes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from simpo_lifter.geometry import LiftGeometry
from simpo_lifter.lift import MAX_SPEED as LIFT_SPEED
from simpo_lifter.lift import Lift
from simpo_lifter.stability import SPEED_MARGIN, assess

from simpo_trolley.geometry import ON_RAIL
from simpo_trolley.rail import END_MARGIN, MAX_SPEED, RailDrive


@dataclass(frozen=True)
class Camera:
    """What one picture covers. Placeholders until a camera is chosen and measured."""

    distance: float = 0.55  # from the lens to the leaves facing the path
    vertical_fov_deg: float = 60.0
    horizontal_fov_deg: float = 45.0
    overlap: float = 0.25  # share of each picture repeated in the next

    def covers(self, fov_deg: float) -> float:
        return 2 * self.distance * math.tan(math.radians(fov_deg) / 2)

    @property
    def height_step(self) -> float:
        return self.covers(self.vertical_fov_deg) * (1 - self.overlap)

    @property
    def picture_spacing(self) -> float:
        return self.covers(self.horizontal_fov_deg) * (1 - self.overlap)


def pass_heights(
    bottom: float, top: float, camera: Camera, lift: LiftGeometry = ON_RAIL
) -> list[float]:
    """Camera heights that cover the crop from `bottom` to `top`, lowest first.

    Raises ValueError if the mast cannot bring the camera high enough.
    """
    half = camera.covers(camera.vertical_fov_deg) / 2
    first, last = bottom + half, top - half
    if last > lift.lift_max:
        raise ValueError(
            f"covering up to {top:.1f} m needs the camera at {last:.2f} m; "
            f"the mast reaches {lift.lift_max:.2f} m"
        )
    first = max(first, lift.lift_min)
    count = max(1, math.ceil((last - first) / camera.height_step) + 1)
    if count == 1:
        return [max(first, min(last, (first + last) / 2))]
    return [first + i * (last - first) / (count - 1) for i in range(count)]


def rail_speed_for(height: float, lift: LiftGeometry = ON_RAIL) -> float:
    """The fastest the trolley may run on the rail with its tool plate at this height."""
    safe = assess(height, lift.rated_load, lift).tipping_speed() / SPEED_MARGIN
    return min(MAX_SPEED, safe)


def estimate_minutes(rail_length: float, heights: list[float], lift: LiftGeometry = ON_RAIL):
    """Rough time to scan one path: the passes, plus raising and lowering the mast."""
    run = rail_length - 2 * END_MARGIN
    driving = sum(run / rail_speed_for(h, lift) for h in heights)
    lifting = (2 * (max(heights) - lift.travel_height)) / LIFT_SPEED
    return (driving + lifting) / 60


class Scout:
    """Runs the passes: lift to a height, drive to the other end, and so on."""

    def __init__(
        self, rail: RailDrive, lift: Lift, heights: list[float], camera: Camera, pictures: list
    ) -> None:
        self.rail = rail
        self.lift = lift
        self.camera = camera
        self.pictures = pictures  # (position, height) of every picture taken
        self.failed: str | None = None
        ends = (END_MARGIN, rail.rail_length - END_MARGIN)
        self._steps: list[tuple[str, float]] = []
        for i, height in enumerate(heights):
            self._steps += [("lift", height), ("drive", ends[(i + 1) % 2])]
        self._steps += [("drive", ends[0]), ("lift", lift.geometry.travel_height)]
        self._started = False
        self._next_picture = 0.0
        self._direction = 1

    @property
    def done(self) -> bool:
        return not self._steps and not self.failed

    def step(self) -> None:
        """Decide what the rail drive and the mast should do next. Call before stepping them."""
        if self.failed or not self._steps:
            return
        self.failed = self.rail.fault or self.lift.fault
        if self.failed:
            return
        kind, value = self._steps[0]
        mover = self.lift if kind == "lift" else self.rail
        if not self._started:
            self.rail.speed_limit = rail_speed_for(self.lift.height, self.lift.geometry)
            refusal = mover.go_to(value)
            if refusal:
                self.failed = refusal
                return
            self._started = True
            self._next_picture = self.rail.position
            self._direction = 1 if value > self.rail.position else -1
        elif not mover.busy:
            self._steps.pop(0)
            self._started = False
            return
        scanning = kind == "drive" and len(self._steps) > 2
        if scanning and (self.rail.position - self._next_picture) * self._direction >= 0:
            self.pictures.append((self._next_picture, self.lift.height))
            self._next_picture += self._direction * self.camera.picture_spacing
