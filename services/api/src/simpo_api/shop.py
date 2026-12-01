"""Wallet and ordering endpoints for residents, and the operator's admin endpoints.

Residents authenticate with the bearer token issued when they are registered. Admin
endpoints require the service's admin token and are disabled when none is configured.
"""

import hmac
import time
from collections.abc import Callable
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from simpo_orders import DAILY_ALLOWANCE, MenuItem, OrderError, Resident, Shop

Text = Annotated[str, Field(min_length=1, max_length=200)]


class OrderRequest(BaseModel):
    items: dict[str, int] = Field(description="Quantity per menu item id")
    idempotency_key: Annotated[str, Field(min_length=8, max_length=64)]


class ResidentRequest(BaseModel):
    name: Text
    address: Text


class MenuItemRequest(BaseModel):
    name: Text
    description: Annotated[str, Field(max_length=500)] = ""
    price: Annotated[int, Field(gt=0)]
    available: Annotated[int, Field(ge=0)]


def _bearer(authorization: str | None) -> str | None:
    scheme, _, token = (authorization or "").partition(" ")
    return token if scheme.lower() == "bearer" and token else None


def shop_router(
    shop: Shop, admin_token: str | None, clock: Callable[[], float] = time.time
) -> APIRouter:
    router = APIRouter(prefix="/api")

    async def resident(authorization: Annotated[str | None, Header()] = None) -> Resident:
        token = _bearer(authorization)
        found = shop.resident_by_token(token) if token else None
        if found is None:
            raise HTTPException(401, "Sign in with your access code.")
        return found

    async def admin(authorization: Annotated[str | None, Header()] = None) -> None:
        if not admin_token:
            raise HTTPException(403, "The admin API is disabled: no admin token is configured.")
        token = _bearer(authorization)
        if token is None or not hmac.compare_digest(token.encode(), admin_token.encode()):
            raise HTTPException(401, "Invalid admin token.")

    Signed = Annotated[Resident, Depends(resident)]
    as_admin = [Depends(admin)]

    @router.get("/menu")
    async def menu() -> list[dict]:
        return [asdict(item) for item in shop.menu()]

    @router.get("/me")
    async def me(who: Signed) -> dict:
        return {
            **asdict(who),
            "balance": shop.ledger.balance(who.account, clock()),
            "allowance_per_day": DAILY_ALLOWANCE,
        }

    @router.get("/me/transactions")
    async def transactions(who: Signed) -> list[dict]:
        """Recent wallet activity; amounts are positive for credits received."""
        return [
            {
                "created_at": t.created_at,
                "amount": t.amount if t.to_account == who.account else -t.amount,
                "kind": t.kind,
                "reference": t.reference,
            }
            for t in shop.ledger.history(who.account)
        ]

    @router.get("/orders")
    async def orders(who: Signed) -> list[dict]:
        return [asdict(order) for order in shop.orders_for(who)]

    @router.post("/orders", status_code=201)
    async def place_order(request: OrderRequest, who: Signed) -> dict:
        try:
            return asdict(shop.place_order(who, request.items, request.idempotency_key, clock()))
        except OrderError as error:
            raise HTTPException(409, str(error)) from error

    @router.post("/orders/{order_id}/cancel")
    async def cancel_order(order_id: str, who: Signed) -> dict:
        try:
            return asdict(shop.cancel_order(who, order_id, clock()))
        except KeyError:
            raise HTTPException(404, "No such order.") from None
        except OrderError as error:
            raise HTTPException(409, str(error)) from error

    @router.post("/admin/residents", status_code=201, dependencies=as_admin)
    async def register_resident(request: ResidentRequest) -> dict:
        """Register a resident. The token in the response is shown only this once."""
        created, token = shop.register_resident(request.name, request.address, clock())
        return {**asdict(created), "token": token}

    @router.put("/admin/menu/{item_id}", dependencies=as_admin)
    async def set_menu_item(item_id: str, request: MenuItemRequest) -> dict:
        item = MenuItem(id=item_id, **request.model_dump())
        shop.set_menu_item(item)
        return asdict(item)

    @router.get("/admin/orders", dependencies=as_admin)
    async def open_orders() -> list[dict]:
        return [asdict(order) for order in shop.open_orders()]

    @router.post("/admin/orders/{order_id}/advance", dependencies=as_admin)
    async def advance_order(order_id: str) -> dict:
        try:
            return asdict(shop.advance_order(order_id, clock()))
        except KeyError:
            raise HTTPException(404, "No such order.") from None
        except OrderError as error:
            raise HTTPException(409, str(error)) from error

    return router
