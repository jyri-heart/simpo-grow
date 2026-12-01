"""Motor driver for a hoverboard mainboard running the open FOC firmware, over a serial port.

UNVERIFIED ON HARDWARE. The message layout follows the published serial protocol of the
"hoverboard-firmware-hack-FOC" project as remembered, and must be checked against the
firmware version actually flashed before the wheels are allowed to touch the floor. The
scale and sign constants are placeholders to be measured on the bench.

Message layout, little-endian:
    command:  start (0xABCD), steer, speed, checksum
    feedback: start (0xABCD), cmd1, cmd2, speed right, speed left, battery (V x 100),
              board temperature (C x 10), LED word, checksum
The checksum is the exclusive-or of every 16-bit field before it.
"""

from __future__ import annotations

import math
import struct
from dataclasses import dataclass
from functools import reduce

START = 0xABCD
COMMAND = struct.Struct("<HhhH")
FEEDBACK = struct.Struct("<HhhhhhhHH")
COMMAND_RANGE = 1000  # the firmware accepts steer and speed from -1000 to 1000


def _checksum(values) -> int:
    return reduce(lambda a, b: a ^ (b & 0xFFFF), values, 0)


def pack_command(steer: int, speed: int) -> bytes:
    steer = max(-COMMAND_RANGE, min(COMMAND_RANGE, steer))
    speed = max(-COMMAND_RANGE, min(COMMAND_RANGE, speed))
    return COMMAND.pack(START, steer, speed, _checksum((START, steer, speed)))


@dataclass(frozen=True)
class Feedback:
    speed_right_rpm: int
    speed_left_rpm: int
    battery_volts: float
    board_temp_c: float


def parse_feedback(frame: bytes) -> Feedback | None:
    """Decode one feedback frame, or return None if it is damaged."""
    if len(frame) != FEEDBACK.size:
        return None
    *fields, checksum = FEEDBACK.unpack(frame)
    if fields[0] != START or _checksum(fields) != checksum:
        return None
    _, _, _, right, left, battery, temperature, _ = fields
    return Feedback(right, left, battery / 100, temperature / 10)


@dataclass
class HoverboardMotors:
    """Adapts the mainboard to the `Motors` interface the drive base expects.

    The board has no wheel encoders that it reports, only speeds, so wheel angles are
    estimated by adding up speed over time. That drifts; treat the resulting odometry as
    rough until it is fused with the lidar.
    """

    port: object  # anything with write(bytes), such as a pyserial Serial
    units_per_rad_s: float = 30 / math.pi  # command units per rad/s; assumes units are rpm
    right_sign: int = 1  # set to -1 if the right wheel runs backwards
    left_sign: int = 1
    left_angle: float = 0.0
    right_angle: float = 0.0

    def set_wheel_speeds(self, left: float, right: float) -> None:
        left_units = self.left_sign * left * self.units_per_rad_s
        right_units = self.right_sign * right * self.units_per_rad_s
        speed = round((left_units + right_units) / 2)
        steer = round((left_units - right_units) / 2)
        self.port.write(pack_command(steer, speed))

    def feedback_received(self, feedback: Feedback, dt: float) -> None:
        """Add the movement of the last `dt` seconds to the wheel angle estimates."""
        rad_per_rpm = math.pi / 30
        self.left_angle += self.left_sign * feedback.speed_left_rpm * rad_per_rpm * dt
        self.right_angle += self.right_sign * feedback.speed_right_rpm * rad_per_rpm * dt

    def wheel_angles(self) -> tuple[float, float]:
        return self.left_angle, self.right_angle
