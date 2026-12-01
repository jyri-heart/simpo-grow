import pytest
from fastapi.testclient import TestClient
from simpo_api.app import create_app
from simpo_api.store import TelemetryStore
from simpo_ledger import Ledger
from simpo_ledger.db import connect
from simpo_orders import MenuItem, Shop

DAY = 86400.0
ADMIN = {"Authorization": "Bearer admin-secret"}


class Clock:
    now = DAY

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def api():
    clock = Clock()
    db = connect()
    shop = Shop(db, Ledger(db, now=0.0))
    shop.set_menu_item(MenuItem("soup", "Tomato soup", "With basil", 30, 5))
    _, token = shop.register_resident("Alice", "Kasvihuonekatu 1", now=0.0)
    client = TestClient(
        create_app(TelemetryStore(), shop=shop, admin_token="admin-secret", clock=clock)
    )
    client.alice = {"Authorization": f"Bearer {token}"}
    client.clock = clock
    return client


def order(api, key="key-0001", **items):
    return api.post("/api/orders", json={"items": items, "idempotency_key": key}, headers=api.alice)


def test_menu_is_public_but_wallet_requires_a_valid_token(api):
    assert api.get("/api/menu").json()[0]["name"] == "Tomato soup"
    assert api.get("/api/me").status_code == 401
    assert api.get("/api/me", headers={"Authorization": "Bearer nope"}).status_code == 401
    assert api.get("/api/orders").status_code == 401
    assert (
        api.post("/api/orders", json={"items": {}, "idempotency_key": "k" * 8}).status_code == 401
    )


def test_balance_grows_with_time(api):
    assert api.get("/api/me", headers=api.alice).json()["balance"] == 100
    api.clock.now = 2.5 * DAY
    me = api.get("/api/me", headers=api.alice).json()
    assert me["balance"] == 250
    assert me["name"] == "Alice"
    assert me["allowance_per_day"] == 100
    assert me["balance_cap"] == 300
    api.clock.now = 40 * DAY
    assert api.get("/api/me", headers=api.alice).json()["balance"] == 300
    assert "token" not in str(me)


def test_order_flow(api):
    placed = order(api, soup=2)
    assert placed.status_code == 201
    assert placed.json()["total"] == 60
    assert api.get("/api/me", headers=api.alice).json()["balance"] == 40
    assert api.get("/api/menu").json()[0]["available"] == 3
    assert [o["id"] for o in api.get("/api/orders", headers=api.alice).json()] == [
        placed.json()["id"]
    ]
    activity = api.get("/api/me/transactions", headers=api.alice).json()
    assert [(t["kind"], t["amount"]) for t in activity] == [("order", -60), ("allowance", 100)]

    assert order(api, soup=2).json()["id"] == placed.json()["id"]  # retry, not a new order
    assert api.get("/api/me", headers=api.alice).json()["balance"] == 40

    cancelled = api.post(f"/api/orders/{placed.json()['id']}/cancel", headers=api.alice)
    assert cancelled.json()["status"] == "cancelled"
    assert api.get("/api/me", headers=api.alice).json()["balance"] == 100


def test_unaffordable_and_invalid_orders_are_refused_with_a_message(api):
    refused = order(api, soup=4)
    assert refused.status_code == 409
    assert refused.json()["detail"] == "This order costs 120 credits and you have 100."
    assert order(api, soup=6).status_code == 409
    assert order(api, pizza=1).status_code == 409
    assert order(api, key="short", soup=1).status_code == 422
    assert api.post("/api/orders/nope/cancel", headers=api.alice).status_code == 404
    assert api.get("/api/me", headers=api.alice).json()["balance"] == 100


def test_admin_api_requires_the_admin_token(api):
    body = {"name": "Bob", "address": "Kasvihuonekatu 2"}
    assert api.post("/api/admin/residents", json=body).status_code == 401
    assert api.post("/api/admin/residents", json=body, headers=api.alice).status_code == 401
    assert api.get("/api/admin/orders", headers=api.alice).status_code == 401


def test_admin_registers_residents_stocks_the_menu_and_advances_orders(api):
    bob = api.post(
        "/api/admin/residents", json={"name": "Bob", "address": "Kasvihuonekatu 2"}, headers=ADMIN
    )
    assert bob.status_code == 201
    bob_auth = {"Authorization": f"Bearer {bob.json()['token']}"}
    assert api.get("/api/me", headers=bob_auth).json()["balance"] == 0

    item = {"name": "Green salad", "description": "", "price": 20, "available": 4}
    assert api.put("/api/admin/menu/salad", json=item, headers=ADMIN).status_code == 200
    assert api.put("/api/admin/menu/x", json={**item, "price": 0}, headers=ADMIN).status_code == 422
    assert [i["id"] for i in api.get("/api/menu").json()] == ["salad", "soup"]

    order_id = order(api, soup=1).json()["id"]
    assert [o["id"] for o in api.get("/api/admin/orders", headers=ADMIN).json()] == [order_id]
    for expected in ("preparing", "out_for_delivery", "delivered"):
        advanced = api.post(f"/api/admin/orders/{order_id}/advance", headers=ADMIN)
        assert advanced.json()["status"] == expected
    assert api.post(f"/api/admin/orders/{order_id}/advance", headers=ADMIN).status_code == 409
    assert api.get("/api/admin/orders", headers=ADMIN).json() == []


def test_admin_api_is_disabled_without_a_configured_token():
    db = connect()
    shop = Shop(db, Ledger(db, now=0.0))
    client = TestClient(create_app(TelemetryStore(), shop=shop))
    response = client.get("/api/admin/orders", headers=ADMIN)
    assert response.status_code == 403


def test_admin_sees_metrics_and_can_change_the_allowance(api):
    order(api, soup=2)
    assert order(api, key="key-0002", soup=9).status_code == 409  # more than there is
    written = api.post("/api/admin/menu/soup/write-off", json={"quantity": 2}, headers=ADMIN)
    assert written.json()["available"] == 1
    assert (
        api.post("/api/admin/menu/soup/write-off", json={"quantity": 5}, headers=ADMIN).status_code
        == 409
    )
    assert (
        api.post("/api/admin/menu/nope/write-off", json={"quantity": 1}, headers=ADMIN).status_code
        == 404
    )

    metrics = api.get("/api/admin/metrics", headers=ADMIN).json()
    assert metrics["portions_served"] == 2
    assert metrics["portions_wasted"] == 2
    assert metrics["orders_refused_for_stock"] == 1
    assert metrics["credits"] == {"issued": 100, "redeemed": 60, "circulating": 40}
    assert metrics["suggested_allowance"] == 90  # an order was refused for lack of stock
    assert api.get("/api/admin/metrics").status_code == 401

    assert api.put("/api/admin/allowance", json={"per_day": 90}, headers=ADMIN).json() == {
        "allowance_per_day": 90
    }
    me = api.get("/api/me", headers=api.alice).json()
    assert (me["allowance_per_day"], me["balance_cap"], me["balance"]) == (90, 270, 40)
    assert api.put("/api/admin/allowance", json={"per_day": 0}, headers=ADMIN).status_code == 422
    assert api.put("/api/admin/allowance", json={"per_day": 90}).status_code == 401
