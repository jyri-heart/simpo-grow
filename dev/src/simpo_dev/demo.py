"""Demo data and a stand-in for the kitchen and delivery robots, for local development only."""

from __future__ import annotations

import asyncio
import time

from simpo_orders import MenuItem, Shop

STAGE_SECONDS = 8.0  # how long a demo order spends in each stage
HEAD_START_DAYS = 2  # the demo resident starts with this much allowance already earned

MENU = [
    MenuItem(
        "tomato-soup", "Tomato and basil soup", "Vine tomatoes, fresh basil, sourdough", 30, 12
    ),
    MenuItem(
        "garden-salad", "Garden salad bowl", "Butterhead, cucumber, radish, herb dressing", 25, 8
    ),
    MenuItem("pesto-pasta", "Herb pesto pasta", "Basil and parsley pesto, cherry tomatoes", 35, 6),
    MenuItem(
        "veggie-wrap", "Crunchy veggie wrap", "Pepper, cucumber, leaves, yoghurt sauce", 30, 4
    ),
    MenuItem("pepper-stew", "Roasted pepper stew", "Sweet peppers, tomato, chili", 35, 0),
    MenuItem("strawberry-bowl", "Strawberry bowl", "Greenhouse strawberries and mint", 20, 15),
]


def seed(shop: Shop) -> str:
    """Stock the demo menu and register a demo resident. Returns the resident's token."""
    for item in MENU:
        shop.set_menu_item(item)
    registered_at = time.time() - HEAD_START_DAYS * 86400
    _, token = shop.register_resident("Aino", "Kasvihuonekatu 1", registered_at)
    return token


async def fulfil_orders(shop: Shop) -> None:
    """Advance every open order one stage at a time, as the kitchen and robots will later."""
    while True:
        await asyncio.sleep(1)
        now = time.time()
        for order in shop.open_orders():
            if now - order.updated_at >= STAGE_SECONDS:
                shop.advance_order(order.id, now)
