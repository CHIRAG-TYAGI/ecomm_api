from typing import List, Optional, Tuple
from fastapi import HTTPException
from ..models.order import Order, OrderCreate, OrderUpdate, OrderStatus, OrderResponse
from ..repositories.order import OrderRepository
from ..repositories.product import ProductRepository
from ..models.product import Product

class OrderService:
    def __init__(self, order_repository: OrderRepository, product_repository: ProductRepository):
        self.repository = order_repository
        self.product_repository = product_repository

    def create_order(self, order_data: OrderCreate) -> OrderResponse:
        """Create a new order and update product stock atomically"""
        # Get product and verify stock
        product = self.product_repository.get(order_data.product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        if product.stock < order_data.quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")

        # Create order
        order = Order(**order_data.model_dump())
        
        # Update product stock
        product.stock -= order_data.quantity
        updated_product = self.product_repository.update(product.id, product)
        if not updated_product:
            raise HTTPException(status_code=500, detail="Failed to update product stock")

        # Save order
        created_order = self.repository.create(order)
        
        # Create response
        return OrderResponse(
            **created_order.model_dump(),
            product_name=product.name,
            product_sku=product.sku,
            total_price=float(product.price * order_data.quantity)
        )

    def get_order(self, order_id: str) -> Optional[OrderResponse]:
        """Get an order by ID with product details"""
        order = self.repository.get(order_id)
        if not order:
            return None

        product = self.product_repository.get(order.product_id)
        if not product:
            raise HTTPException(status_code=500, detail="Product not found for order")

        return OrderResponse(
            **order.model_dump(),
            product_name=product.name,
            product_sku=product.sku,
            total_price=float(product.price * order.quantity)
        )

    def update_order_status(self, order_id: str, status: OrderStatus) -> Optional[OrderResponse]:
        """Update order status with validation"""
        order = self.repository.get(order_id)
        if not order:
            return None

        # Validate status transition
        if not self._is_valid_status_transition(order.status, status):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status transition from {order.status} to {status}"
            )

        updated_order = self.repository.update_status(order_id, status)
        if not updated_order:
            return None

        return self.get_order(order_id)

    def _is_valid_status_transition(self, current: OrderStatus, new: OrderStatus) -> bool:
        """Validate order status transitions"""
        valid_transitions = {
            OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
            OrderStatus.PAID: {OrderStatus.COMPLETED, OrderStatus.CANCELLED},
            OrderStatus.COMPLETED: set(),  # No transitions allowed
            OrderStatus.CANCELLED: set()   # No transitions allowed
        }
        return new in valid_transitions.get(current, set())
