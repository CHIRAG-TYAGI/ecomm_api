from fastapi.testclient import TestClient
import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.main import app
from src.models.product import ProductCreate
from src.models.order import OrderCreate, OrderStatus
from src.dependencies import product_service, order_service

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_storage():
    """Clear all storage before each test"""
    product_service.repository.store.clear()
    order_service.repository.store.clear()
    yield

def test_create_product(sku="TEST001"):
    product_data = {
        "sku": sku,
        "name": "Test Product",
        "price": 99.99,
        "stock": 10
    }
    response = client.post("/products/", json=product_data)
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == product_data["sku"]
    return data["id"]

def test_create_duplicate_product():
    # First create a product
    test_create_product("TEST002")
    # Try to create another product with the same SKU
    product_data = {
        "sku": "TEST002",
        "name": "Test Product",
        "price": 99.99,
        "stock": 10
    }
    response = client.post("/products/", json=product_data)
    assert response.status_code == 409

def test_get_product():
    product_id = test_create_product()
    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id

def test_create_order():
    product_id = test_create_product()
    order_data = {
        "product_id": product_id,
        "quantity": 2
    }
    response = client.post("/orders/", json=order_data)
    assert response.status_code == 201
    data = response.json()
    assert data["product_id"] == product_id
    assert data["status"] == "PENDING"
    return data["id"]

def test_update_order_status():
    order_id = test_create_order()
    update_data = {"status": "PAID"}
    response = client.put(f"/orders/{order_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "PAID"

def test_invalid_order_status_transition():
    order_id = test_create_order()
    # Try to move from PENDING to COMPLETED (invalid transition)
    update_data = {"status": "COMPLETED"}
    response = client.put(f"/orders/{order_id}", json=update_data)
    assert response.status_code == 400

def test_insufficient_stock():
    product_id = test_create_product()  # Creates with stock 10
    order_data = {
        "product_id": product_id,
        "quantity": 11  # More than available stock
    }
    response = client.post("/orders/", json=order_data)
    assert response.status_code == 400
