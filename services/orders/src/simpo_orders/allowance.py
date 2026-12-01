"""A simple rule for nudging the daily allowance towards the food supply.

It suggests; it does not decide. The thresholds and step are starting points to be tuned
against real weeks of data, and a person applies the result.
"""

from __future__ import annotations

SHORTAGE_LIMIT = 0.05  # more than this share of wanted portions unavailable: too many credits
WASTE_LIMIT = 0.10  # more than this share of portions thrown away: too few credits
STEP = 0.10  # change by this fraction at a time
MINIMUM, MAXIMUM = 30, 300


def suggest_allowance(current: int, waste_share: float, shortage_share: float) -> int:
    """The allowance to try next, given how the last period went.

    Shortage is acted on before waste: when both are high the menu is mismatched to what
    people want, and issuing more credits would only add to the orders that cannot be met.
    """
    if shortage_share > SHORTAGE_LIMIT:
        suggestion = current * (1 - STEP)
    elif waste_share > WASTE_LIMIT:
        suggestion = current * (1 + STEP)
    else:
        return current
    return max(MINIMUM, min(MAXIMUM, round(suggestion)))
