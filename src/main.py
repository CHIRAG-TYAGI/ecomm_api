from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import hmac
import hashlib
from typing import Dict

from .api import products_router, orders_router
from .models.order import OrderStatus
from .services.order import OrderService
from .dependencies import get_order_service

app = FastAPI(
    title="E-Commerce Microservice API",
    description="""
    A microservice-based e-commerce API with product and order management.
    Includes webhook support for payment processing and comprehensive error handling.
    """,
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Error Responses
class ErrorResponse:
    @staticmethod
    def not_found(detail: str) -> Dict:
        return {"error": "Not Found", "detail": detail}

    @staticmethod
    def bad_request(detail: str) -> Dict:
        return {"error": "Bad Request", "detail": detail}

    @staticmethod
    def conflict(detail: str) -> Dict:
        return {"error": "Conflict", "detail": detail}

# Exception Handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=404,
        content=ErrorResponse.not_found(str(exc.detail))
    )

@app.exception_handler(400)
async def bad_request_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=400,
        content=ErrorResponse.bad_request(str(exc.detail))
    )

@app.exception_handler(409)
async def conflict_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=409,
        content=ErrorResponse.conflict(str(exc.detail))
    )

# Include routers
# Include routers
app.include_router(products_router)
app.include_router(orders_router)

# Webhook handling
WEBHOOK_SECRET = "your-secret-key"  # Should be in environment variables
processed_events = set()  # In a real app, use Redis or database

def verify_signature(payload: bytes, signature: str) -> bool:
    """Verify webhook signature"""
    expected = hmac.new(
        WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)

@app.post("/webhooks/payment")
async def payment_webhook(
    request: Request,
    service: OrderService = Depends(get_order_service)
):
    """
    Payment webhook endpoint
    
    Headers:
    - X-Webhook-Signature: HMAC SHA-256 signature
    - X-Event-Id: Unique event ID for replay protection
    """
    signature = request.headers.get("X-Webhook-Signature")
    event_id = request.headers.get("X-Event-Id")
    
    if not signature or not event_id:
        raise HTTPException(status_code=401, detail="Missing required headers")
    
    # Prevent replay attacks
    if event_id in processed_events:
        return JSONResponse(status_code=200, content={"status": "Already processed"})
    
    # Verify signature
    payload = await request.body()
    if not verify_signature(payload, signature):
        raise HTTPException(status_code=403, detail="Invalid signature")
    
    # Process payment
    try:
        data = await request.json()
        order_id = data.get("order_id")
        if data.get("status") == "succeeded":
            service.update_order_status(order_id, OrderStatus.PAID)
            processed_events.add(event_id)  # Mark as processed
            return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
