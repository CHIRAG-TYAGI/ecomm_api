from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException

from ..dependencies import get_order_service
from ..models.order import OrderCreate, OrderResponse, OrderStatus, OrderUpdate
from ..services.order import OrderService

router = APIRouter(
    prefix="/orders",
    tags=["orders"],
)


@router.post("/", response_model=OrderResponse, status_code=201)
async def create_order(
    order: OrderCreate,
    idempotency_key: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    service: OrderService = Depends(get_order_service),
):
    """Create a new order with atomic stock reservation and optional Idempotency-Key."""
    try:
        return service.create_order(order, idempotency_key=idempotency_key)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str, service: OrderService = Depends(get_order_service)):
    """Get order details including product information and total price."""
    order = service.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: str,
    order_update: OrderUpdate,
    service: OrderService = Depends(get_order_service),
):
    """Update order status with transition checks and stock rollback on cancellation."""
    try:
        order = service.update_order_status(order_id, order_update.status)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return order
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.delete("/{order_id}", status_code=204)
async def cancel_order(order_id: str, service: OrderService = Depends(get_order_service)):
    """Cancel an order and restore reserved product inventory."""
    try:
        order = service.update_order_status(order_id, OrderStatus.CANCELLED)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
