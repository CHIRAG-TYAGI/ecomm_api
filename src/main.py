import hashlib
import hmac
import os
import threading
import uuid
from typing import Dict

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .api import orders_router, products_router
from .dependencies import get_order_service
from .models.order import OrderStatus
from .services.order import OrderService

app = FastAPI(
    title="E-Commerce Microservice API",
    description="Microservice e-commerce backend with atomic stock control, idempotent order creation, HMAC webhook replay protection, and security headers.",
    version="1.1.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Idempotency-Key", "X-Request-Id"],
)


@app.middleware("http")
async def security_and_correlation_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-Id"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    return response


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


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=404, content=ErrorResponse.not_found(str(exc.detail)))


@app.exception_handler(400)
async def bad_request_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=400, content=ErrorResponse.bad_request(str(exc.detail)))


@app.exception_handler(409)
async def conflict_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=409, content=ErrorResponse.conflict(str(exc.detail)))


app.include_router(products_router)
app.include_router(orders_router)

_webhook_lock = threading.Lock()
processed_events: set[str] = set()


def get_webhook_secret() -> str:
    """Load webhook signing secret from ECOMM_WEBHOOK_SECRET without insecure fallback defaults."""
    secret = os.getenv("ECOMM_WEBHOOK_SECRET", "").strip()
    if not secret:
        raise HTTPException(status_code=503, detail="Webhook secret is not configured.")
    return secret


def verify_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Verify HMAC-SHA256 webhook signature using constant-time comparison."""
    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


@app.post("/webhooks/payment")
async def payment_webhook(
    request: Request,
    service: OrderService = Depends(get_order_service),
):
    """Payment webhook endpoint with HMAC SHA-256 verification and replay protection."""
    secret = get_webhook_secret()
    signature = request.headers.get("X-Webhook-Signature")
    event_id = request.headers.get("X-Event-Id")

    if not signature or not event_id:
        raise HTTPException(status_code=401, detail="Missing required headers")

    payload = await request.body()
    if not verify_signature(payload, signature, secret):
        raise HTTPException(status_code=403, detail="Invalid signature")

    with _webhook_lock:
        if event_id in processed_events:
            return JSONResponse(status_code=200, content={"status": "Already processed"})

    try:
        data = await request.json()
        order_id = data.get("order_id")
        event_status = data.get("status")
        if event_status == "succeeded":
            updated = service.update_order_status(order_id, OrderStatus.PAID)
            if updated is None:
                raise HTTPException(status_code=404, detail="Order not found")
            with _webhook_lock:
                processed_events.add(event_id)
            return {"status": "success", "order_id": order_id}

        with _webhook_lock:
            processed_events.add(event_id)
        return {"status": "ignored", "event_status": event_status}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
