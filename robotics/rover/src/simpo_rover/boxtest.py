"""Turn a measured cooling curve of the insulated box into the numbers the design needs.

A run is a CSV file: lines starting with `#` give what was in the box, and the rest are
readings of time and temperature. See hardware/robots/delivery-rover/box-test/README.md for
how to make one, and `template.csv` beside it for the layout.

The fit assumes what `thermal.py` assumes: the contents are one lump that drifts towards the
outside temperature at a rate proportional to the difference. If that is a poor description
of the run, the reported `fit` (R squared) is low, and the model needs changing, not the
numbers.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from pathlib import Path

from simpo_rover.thermal import COLD_LIMIT, HOT_LIMIT, THERMOBOX, WATER_HEAT, Box


@dataclass(frozen=True)
class Run:
    """One measured run. Times in minutes, temperatures in °C."""

    name: str
    contents_kg: float
    heat_capacity: float  # kJ per kg per kelvin of the contents
    ambient: float
    readings: tuple[tuple[float, float], ...]
    notes: str = ""

    @property
    def capacity(self) -> float:
        """Heat capacity of the contents, in joules per kelvin."""
        return self.contents_kg * self.heat_capacity * 1000


@dataclass(frozen=True)
class Result:
    loss: float  # W per kelvin, the box's measured heat loss with these contents
    time_constant_min: float
    fit: float  # R squared of the straight line through ln(difference) against time
    crossed_at_min: float | None  # when the readings themselves crossed the limit
    limit: float
    leak_factor: float  # what Box.leak_factor would have to be to give this loss


def parse(text: str, name: str = "run") -> Run:
    """Read a run from the text of a CSV file. Raises ValueError with the line at fault."""
    facts: dict[str, str] = {}
    readings: list[tuple[float, float]] = []
    ambients: list[float] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            key, _, value = line[1:].partition(":")
            if value.strip():
                facts[key.strip().lower()] = value.strip()
            continue
        cells = [cell.strip() for cell in line.split(",")]
        try:
            minute, temperature = float(cells[0]), float(cells[1])
        except (ValueError, IndexError):
            if not readings and not cells[0].replace(".", "").isdigit():
                continue  # the column headings
            raise ValueError(f"line {number}: expected minutes,temp_c but found {raw!r}") from None
        readings.append((minute, temperature))
        if len(cells) > 2 and cells[2]:
            ambients.append(float(cells[2]))

    def number_of(key: str, default: float | None = None) -> float:
        if key not in facts:
            if default is None:
                raise ValueError(f"the file does not say `# {key}: ...`")
            return default
        return float(facts[key])

    if len(readings) < 3:
        raise ValueError("a run needs at least three readings")
    if any(b[0] <= a[0] for a, b in zip(readings, readings[1:], strict=False)):
        raise ValueError("the times must increase from one reading to the next")
    ambient = sum(ambients) / len(ambients) if ambients else number_of("ambient_c")
    return Run(
        name=name,
        contents_kg=number_of("contents_kg"),
        heat_capacity=number_of("heat_capacity_kj_per_kg_k", WATER_HEAT),
        ambient=ambient,
        readings=tuple(readings),
        notes=facts.get("notes", ""),
    )


def load(path: str | Path) -> Run:
    path = Path(path)
    return parse(path.read_text(), path.stem)


def analyse(run: Run, box: Box = THERMOBOX) -> Result:
    """Fit the run and say what it means for the box."""
    start = run.readings[0][1]
    hot = start > run.ambient
    limit = HOT_LIMIT if hot else COLD_LIMIT
    points = [
        (minute * 60, math.log(abs(temperature - run.ambient)))
        for minute, temperature in run.readings
        if abs(temperature - run.ambient) > 0.5  # too close to the outside to tell anything
    ]
    if len(points) < 3:
        raise ValueError("the contents were never far enough from the outside temperature")
    n = len(points)
    mean_t = sum(t for t, _ in points) / n
    mean_y = sum(y for _, y in points) / n
    spread_t = sum((t - mean_t) ** 2 for t, _ in points)
    spread_y = sum((y - mean_y) ** 2 for _, y in points)
    slope = sum((t - mean_t) * (y - mean_y) for t, y in points) / spread_t
    if slope >= 0:
        raise ValueError("the contents did not drift towards the outside temperature")
    fit = 1.0 if spread_y == 0 else (slope * slope * spread_t) / spread_y
    loss = -slope * run.capacity

    crossed = None
    for (t0, a), (t1, b) in zip(run.readings, run.readings[1:], strict=False):
        if (a - limit) * (b - limit) <= 0 and a != b:
            crossed = t0 + (t1 - t0) * (a - limit) / (a - b)
            break
    return Result(
        loss=loss,
        time_constant_min=-1 / slope / 60,
        fit=fit,
        crossed_at_min=crossed,
        limit=limit,
        leak_factor=box.leak_factor * loss / box.loss,
    )


def measured_box(results: list[Result], box: Box = THERMOBOX) -> Box:
    """The box with its leak factor set to the average of what the runs showed."""
    factor = sum(result.leak_factor for result in results) / len(results)
    return replace(box, leak_factor=factor)


def report(runs: list[Run], box: Box = THERMOBOX) -> str:
    lines = [
        f"model: the box loses {box.loss:.2f} W per degree (leak factor {box.leak_factor:.2f})",
        f"{'run':<22}{'contents':>9}{'outside':>9}{'loss':>10}{'vs model':>10}{'fit':>6}"
        f"{'crossed':>16}",
    ]
    results = []
    for run in runs:
        result = analyse(run, box)
        results.append(result)
        crossed = (
            f"{result.limit:.0f} °C at {result.crossed_at_min:.0f} min"
            if result.crossed_at_min is not None
            else "not reached"
        )
        lines.append(
            f"{run.name:<22}{run.contents_kg:>6.2f} kg{run.ambient:>6.0f} °C"
            f"{result.loss:>6.2f} W/K{result.loss / box.loss:>9.1f}x{result.fit:>6.2f}{crossed:>16}"
        )
    poor = [run.name for run, result in zip(runs, results, strict=True) if result.fit < 0.97]
    if poor:
        lines.append(
            "poor fit in: " + ", ".join(poor) + ". The one-lump model does not describe these "
            "runs; do not carry their loss figure over to other loads."
        )
    fitted = measured_box(results, box)
    lines.append(
        f"measured, on average: {fitted.loss:.2f} W per degree. "
        f"To use it, set leak_factor={fitted.leak_factor:.2f} in thermal.py"
    )
    return "\n".join(lines)
