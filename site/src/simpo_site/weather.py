"""A made-up but plausible year of weather for a site at about 64 degrees north.

The monthly means are round planning figures for inland northern Finland. They are not a
weather record. Day-to-day weather is two slow waves, so every run gives the same year.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

LATITUDE = 64.2
MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
MONTH_TEMP = (-10.5, -10.0, -5.0, 1.5, 8.5, 14.0, 16.5, 14.0, 8.5, 2.5, -3.0, -8.0)  # mean, C
MONTH_SUN = (5, 22, 65, 110, 160, 170, 165, 120, 65, 25, 7, 2)  # kWh per m2 on level ground


@dataclass(frozen=True)
class Hour:
    day: int  # 0 to 364
    hour: int  # 0 to 23
    month: int  # 0 to 11
    temp_c: float
    sun_w: float  # sunshine on level ground, W per m2, averaged over the hour


def month_of(day: int) -> int:
    for month, length in enumerate(MONTH_DAYS):
        if day < length:
            return month
        day -= length
    return 11


def _between_months(values: tuple[float, ...], day: int) -> float:
    """A value for this day that passes through each monthly figure at mid-month."""
    middle, mids = 0.0, []
    for length in MONTH_DAYS:
        mids.append(middle + length / 2)
        middle += length
    for i in range(12):
        a, b = mids[i - 1] - (365 if i == 0 else 0), mids[i]
        if a <= day < b:
            share = (day - a) / (b - a)
            return values[i - 1] + share * (values[i] - values[i - 1])
    share = (day - mids[11]) / (mids[0] + 365 - mids[11])
    return values[11] + share * (values[0] - values[11])


def day_length(day: int, latitude: float = LATITUDE) -> float:
    """Hours between sunrise and sunset."""
    tilt = math.radians(23.44) * math.sin(2 * math.pi * (day - 80) / 365)
    x = -math.tan(math.radians(latitude)) * math.tan(tilt)
    return 24 * math.acos(max(-1.0, min(1.0, x))) / math.pi


def year() -> list[Hour]:
    hours = []
    for day in range(365):
        month = month_of(day)
        spell = 5.0 * math.sin(2 * math.pi * day / 9.3) + 2.5 * math.sin(2 * math.pi * day / 3.7)
        mean = _between_months(MONTH_TEMP, day) + spell
        swing = 2.0 + 3.0 * _between_months(MONTH_SUN, day) / 170
        # a warm spell in winter is cloudy and a warm spell in summer is clear
        cloud = 1.0 + 0.35 * math.sin(2 * math.pi * day / 5.3 + 1.0)
        daily_wh = 1000 * _between_months(MONTH_SUN, day) / 30.4 * cloud
        light = day_length(day)
        rise, peak = 12 - light / 2, 0.0
        if light > 0:
            peak = daily_wh * math.pi / (2 * light)  # a half sine over the daylight hours
        for hour in range(24):
            temp = mean + swing * math.cos(2 * math.pi * (hour - 15) / 24)
            middle = hour + 0.5
            sun = 0.0
            if light > 0 and rise < middle < rise + light:
                sun = peak * math.sin(math.pi * (middle - rise) / light)
            hours.append(Hour(day, hour, month, temp, sun))
    return hours
