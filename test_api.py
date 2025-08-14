import requests
import json
import hmac
import hashlib
import uuid
from typing import Dict

BASE_URL = "http://127.0.0.1:8000"
WEBHOOK_SECRET = "your-secret-key"

def print_response(response):
    print(f"\nStatus Code: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))
    print("-" * 80)

def create_product() -> Dict:
    """Create a test product"""
    product_data = {
        "sku": f"PROD{uuid.uuid4().hex[:6]}",
        "name": "Test Product",
        "price": 99.99,
        "stock": 10
    }
    
    print("\nCreating product:")
    print(json.dumps(product_data, indent=2))
    
    response = requests.post(f"{BASE_URL}/products", json=product_data)
    print_response(response)
    return response.json()

def get_products():
    """List all products"""
    print("\nListing products:")
    response = requests.get(f"{BASE_URL}/products")
    print_response(response)
    return response.json()

def update_product(product_id: str, new_stock: int):
    """Update product stock"""
    product = requests.get(f"{BASE_URL}/products/{product_id}").json()
    product["stock"] = new_stock
    
    print("\nUpdating product:")
    print(json.dumps(product, indent=2))
    
    response = requests.put(f"{BASE_URL}/products/{product_id}", json=product)
    print_response(response)
    return response.json()

def create_order(product_id: str, quantity: int) -> Dict:
    """Create a test order"""
    order_data = {
        "product_id": product_id,
        "quantity": quantity
    }
    
    print("\nCreating order:")
    print(json.dumps(order_data, indent=2))
    
    response = requests.post(f"{BASE_URL}/orders", json=order_data)
    print_response(response)
    return response.json()

def update_order_status(order_id: str, status: str):
    """Update order status"""
    update_data = {"status": status}
    
    print(f"\nUpdating order {order_id} to {status}:")
    print(json.dumps(update_data, indent=2))
    
    response = requests.put(f"{BASE_URL}/orders/{order_id}", json=update_data)
    print_response(response)
    return response.json()

def send_webhook(order_id: str):
    """Send a payment webhook"""
    payload = {
        "order_id": order_id,
        "status": "succeeded"
    }
    
    # Generate signature
    payload_bytes = json.dumps(payload).encode()
    signature = hmac.new(
        WEBHOOK_SECRET.encode(),
        payload_bytes,
        hashlib.sha256
    ).hexdigest()
    
    headers = {
        "X-Webhook-Signature": signature,
        "X-Event-Id": str(uuid.uuid4())
    }
    
    print("\nSending webhook:")
    print("Payload:", json.dumps(payload, indent=2))
    print("Headers:", json.dumps(headers, indent=2))
    
    response = requests.post(
        f"{BASE_URL}/webhooks/payment",
        json=payload,
        headers=headers
    )
    print_response(response)
    return response.json()

def run_complete_test():
    """Run a complete test flow"""
    # 1. Create a product
    product = create_product()
    product_id = product["id"]
    
    # 2. List products
    products = get_products()
    
    # 3. Update product
    updated_product = update_product(product_id, 20)
    
    # 4. Create an order
    order = create_order(product_id, 2)
    order_id = order["id"]
    
    # 5. Update order to PAID
    updated_order = update_order_status(order_id, "PAID")
    
    # 6. Send webhook
    webhook_response = send_webhook(order_id)
    
    # 7. Verify final order status
    final_order = requests.get(f"{BASE_URL}/orders/{order_id}").json()
    print("\nFinal order status:", final_order["status"])

if __name__ == "__main__":
    run_complete_test()
