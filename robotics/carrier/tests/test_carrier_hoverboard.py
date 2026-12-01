import math
import struct

import pytest
from simpo_carrier.hoverboard import (
    FEEDBACK,
    START,
    HoverboardMotors,
    pack_command,
    parse_feedback,
)


def feedback_frame(right=120, left=-80, battery=3790, temperature=312):
    fields = (START, 0, 0, right, left, battery, temperature, 0)
    checksum = 0
    for value in fields:
        checksum ^= value & 0xFFFF
    return FEEDBACK.pack(*fields, checksum)


def test_command_frame_layout_and_checksum():
    frame = pack_command(steer=-50, speed=300)
    start, steer, speed, checksum = struct.unpack("<HhhH", frame)
    assert (start, steer, speed) == (0xABCD, -50, 300)
    assert checksum == 0xABCD ^ (-50 & 0xFFFF) ^ 300


def test_commands_are_clamped_to_the_firmware_range():
    _, steer, speed, _ = struct.unpack("<HhhH", pack_command(steer=-5000, speed=5000))
    assert (steer, speed) == (-1000, 1000)


def test_feedback_is_decoded():
    feedback = parse_feedback(feedback_frame())
    assert (feedback.speed_right_rpm, feedback.speed_left_rpm) == (120, -80)
    assert feedback.battery_volts == pytest.approx(37.9)
    assert feedback.board_temp_c == pytest.approx(31.2)


def test_damaged_feedback_is_rejected():
    frame = bytearray(feedback_frame())
    frame[6] ^= 0x01
    assert parse_feedback(bytes(frame)) is None
    assert parse_feedback(feedback_frame()[:-1]) is None
    assert parse_feedback(b"\x00" * FEEDBACK.size) is None


class Port:
    def __init__(self):
        self.sent = []

    def write(self, data):
        self.sent.append(struct.unpack("<HhhH", data))


def test_wheel_speeds_become_speed_and_steer():
    port = Port()
    motors = HoverboardMotors(port)
    rpm = 2 * math.pi / 60  # one rpm in rad/s
    motors.set_wheel_speeds(100 * rpm, 100 * rpm)
    motors.set_wheel_speeds(60 * rpm, 100 * rpm)
    assert port.sent[0][1:3] == (0, 100)  # straight: no steer
    assert port.sent[1][1:3] == (-20, 80)


def test_wheel_angles_add_up_from_reported_speed():
    motors = HoverboardMotors(Port())
    for _ in range(60):
        motors.feedback_received(parse_feedback(feedback_frame(right=60, left=30)), dt=1.0)
    left, right = motors.wheel_angles()
    assert right == pytest.approx(60 * 2 * math.pi)  # 60 rpm for a minute is 60 turns
    assert left == pytest.approx(30 * 2 * math.pi)
