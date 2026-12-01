"""FastAPI application: REST, a server-sent event stream and the dashboard files."""

from __future__ import annotations

import asyncio
import math
import time
from collections.abc import Callable
from contextlib import asynccontextmanager
from dataclasses import asdict, fields
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from simpo_controller import GrowRecipe
from simpo_core import Telemetry
from simpo_orders import Shop

from simpo_api.live import Hub, event, ingest
from simpo_api.shop import shop_router
from simpo_api.store import TelemetryStore

STATIC_DIR = Path(__file__).parent / "static"
MAX_HISTORY_POINTS = 600
KEEP_ALIVE_S = 15


def create_app(
    store: TelemetryStore,
    mqtt: tuple[str, int] | None = None,
    shop: Shop | None = None,
    admin_token: str | None = None,
    clock: Callable[[], float] = time.time,
) -> FastAPI:
    """Build the app.

    With `mqtt` set, telemetry is ingested from that broker while the app runs. With `shop`
    set, the meal credit and ordering endpoints and the resident app are served as well.
    """
    hub = Hub()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        task = asyncio.create_task(ingest(*mqtt, store, hub)) if mqtt else None
        yield
        if task:
            task.cancel()

    app = FastAPI(title="Simpo Grow API", lifespan=lifespan)
    app.state.hub = hub

    @app.get("/api/units")
    async def units() -> list[dict]:
        return [
            event(site, telemetry, hub.received_at.get((site, telemetry.unit_id)))
            for site, telemetry in store.latest()
        ]

    @app.get("/api/units/{site}/{unit_id}/history")
    async def history(
        site: str, unit_id: str, hours: float = Query(24, gt=0, le=24 * 31)
    ) -> dict[str, list]:
        """Readings as one list per field, thinned to at most MAX_HISTORY_POINTS."""
        readings = store.history(site, unit_id, hours)
        if not readings:
            raise HTTPException(404, "No telemetry for this unit")
        stride = math.ceil(len(readings) / MAX_HISTORY_POINTS)
        thinned = readings[::-1][::stride][::-1]  # always keeps the newest reading
        return {
            f.name: [getattr(r, f.name) for r in thinned]
            for f in fields(Telemetry)
            if f.name != "unit_id"
        }

    @app.get("/api/recipe")
    async def recipe() -> dict:
        """The grow recipe in use. A single built-in recipe for now."""
        return asdict(GrowRecipe())

    @app.get("/api/stream")
    async def stream() -> StreamingResponse:
        queue = hub.subscribe()

        async def events():
            try:
                yield ": connected\n\n"
                while True:
                    try:
                        message = await asyncio.wait_for(queue.get(), KEEP_ALIVE_S)
                    except TimeoutError:
                        yield ": keep-alive\n\n"
                    else:
                        yield f"data: {message}\n\n"
            finally:
                hub.unsubscribe(queue)

        return StreamingResponse(
            events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"}
        )

    if shop is not None:
        app.include_router(shop_router(shop, admin_token, clock))

    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="dashboard")
    return app
