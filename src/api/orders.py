from fastapi import APIRouter, HTTPException, Depends
from typing import List
from ..models.order import Order, OrderCreate, OrderUpdate, OrderResponse, OrderStatus
from ..services.order import OrderService
from ..dependencies import get_order_service

router = APIRouter(
    prefix="/orders",
    tags=["orders"]
)

@router.post("/", response_model=OrderResponse, status_code=201)
async def create_order(order: OrderCreate, service: OrderService = Depends(get_order_service)):
    """
    Create a new order
    
    - Validates product existence and stock availability
    - Atomically updates product stock
    - Returns order with product details and total price
    """
    try:
        return service.create_order(order)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str, service: OrderService = Depends(get_order_service)):
    """
    Get order details including product information and total price
    """
    order = service.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: str,
    order_update: OrderUpdate,
    service: OrderService = Depends(get_order_service)
):
    """
    Update order status
    
    - Validates status transitions
    - Only allows valid state changes
    - Returns updated order with product details
    """
    try:
        order = service.update_order_status(order_id, order_update.status)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return order
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{order_id}", status_code=204)
async def cancel_order(order_id: str, service: OrderService = Depends(get_order_service)):
    """
    Cancel an order (soft delete)
    
    - Only allows cancellation of PENDING orders
    - Returns 204 on success
    """
    try:
        order = service.update_order_status(order_id, OrderStatus.CANCELLED)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
    except HTTPException as e:
        raise e
