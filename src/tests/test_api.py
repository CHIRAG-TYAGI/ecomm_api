from concurrent.futures import ThreadPoolExecutor
import hashlib
import hmac
import json

from fastapi.testclient import TestClient
import pytest

from src.dependencies import order_service, product_service
from src.main import app, processed_events

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_state(monkeypatch: pytest.MonkeyPatch):
    """Reset repositories, idempotency cache, webhook replay set, and webhook secret before each test."""
    product_service.repository.store.clear()
    product_service.repository._indices["sku"].clear()
    order_service.repository.store.clear()
    order_service.clear_runtime_state()
    processed_events.clear()
    monkeypatch.setenv("ECOMM_WEBHOOK_SECRET", "test-only-hmac-secret")
    yield


def _create_product(sku: str = "TEST001", stock: int = 10, price: float = 99.99) -> str:
    response = client.post(
        "/products/",
        json={"sku": sku, "name": "Test Product", "price": price, "stock": stock},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _create_order(product_id: str, quantity: int = 2, idempotency_key: str | None = None) -> dict:
    headers = {"Idempotency-Key": idempotency_key} if idempotency_key else {}
    response = client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": quantity},
        headers=headers,
    )
    assert response.status_code == 201
    return response.json()


def test_create_duplicate_product_returns_409() -> None:
    _create_product("TEST002")
    duplicate = client.post(
        "/products/",
        json={"sku": "TEST002", "name": "Test Product", "price": 99.99, "stock": 10},
    )
    assert duplicate.status_code == 409


def test_security_headers_and_request_id_present() -> None:
    product_id = _create_product()
    response = client.get(f"/products/{product_id}", headers={"X-Request-Id": "req-abc-123"})
    assert response.status_code == 200
    assert response.headers["X-Request-Id"] == "req-abc-123"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"


def test_idempotency_key_prevents_duplicate_stock_deduction_and_conflicts_on_mismatch() -> None:
    product_id = _create_product(sku="IDEMP01", stock=10)

    first = _create_order(product_id, quantity=3, idempotency_key="order-key-1")
    replay = _create_order(product_id, quantity=3, idempotency_key="order-key-1")
    assert first["id"] == replay["id"]

    product_after = client.get(f"/products/{product_id}").json()
    assert product_after["stock"] == 7

    mismatch = client.post(
        "/orders/",
        json={"product_id": product_id, "quantity": 5},
        headers={"Idempotency-Key": "order-key-1"},
    )
    assert mismatch.status_code == 409


def test_cancelling_order_restores_product_stock() -> None:
    product_id = _create_product(sku="CANCEL01", stock=10)
    order = _create_order(product_id, quantity=4)

    assert client.get(f"/products/{product_id}").json()["stock"] == 6

    cancel_res = client.delete(f"/orders/{order['id']}")
    assert cancel_res.status_code == 204
    assert client.get(f"/products/{product_id}").json()["stock"] == 10
    assert client.get(f"/orders/{order['id']}").json()["status"] == "CANCELLED"


def test_concurrent_orders_never_oversell_inventory() -> None:
    product_id = _create_product(sku="RACE01", stock=2)

    def _place_one(_: int) -> int:
        res = client.post("/orders/", json={"product_id": product_id, "quantity": 1})
        return res.status_code

    with ThreadPoolExecutor(max_workers=5) as pool:
        statuses = list(pool.map(_place_one, range(5)))

    assert statuses.count(201) == 2
    assert statuses.count(400) == 3
    assert client.get(f"/products/{product_id}").json()["stock"] == 0


def test_invalid_order_status_transition_returns_400() -> None:
    product_id = _create_product(sku="TRANS01", stock=5)
    order = _create_order(product_id, quantity=1)
    response = client.put(f"/orders/{order['id']}", json={"status": "COMPLETED"})
    assert response.status_code == 400


def test_payment_webhook_verifies_hmac_replay_and_missing_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    product_id = _create_product(sku="WH01", stock=5)
    order = _create_order(product_id, quantity=1)

    payload = json.dumps({"order_id": order["id"], "status": "succeeded"}).encode("utf-8")
    valid_sig = hmac.new(b"test-only-hmac-secret", payload, hashlib.sha256).hexdigest()

    bad = client.post(
        "/webhooks/payment",
        content=payload,
        headers={"X-Webhook-Signature": "deadbeef", "X-Event-Id": "evt-1", "Content-Type": "application/json"},
    )
    assert bad.status_code == 403

    ok = client.post(
        "/webhooks/payment",
        content=payload,
        headers={"X-Webhook-Signature": valid_sig, "X-Event-Id": "evt-1", "Content-Type": "application/json"},
    )
    assert ok.status_code == 200
    assert client.get(f"/orders/{order['id']}").json()["status"] == "PAID"

    replay = client.post(
        "/webhooks/payment",
        content=payload,
        headers={"X-Webhook-Signature": valid_sig, "X-Event-Id": "evt-1", "Content-Type": "application/json"},
    )
    assert replay.status_code == 200
    assert replay.json()["status"] == "Already processed"

    monkeypatch.delenv("ECOMM_WEBHOOK_SECRET", raising=False)
    unconfigured = client.post(
        "/webhooks/payment",
        content=payload,
        headers={"X-Webhook-Signature": valid_sig, "X-Event-Id": "evt-2", "Content-Type": "application/json"},
    )
    assert unconfigured.status_code == 503
