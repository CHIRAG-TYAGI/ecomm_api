import hashlib
import json
import threading
from typing import Dict, Optional, Tuple

from fastapi import HTTPException

from ..models.order import Order, OrderCreate, OrderResponse, OrderStatus
from ..repositories.order import OrderRepository
from ..repositories.product import ProductRepository


class OrderService:
    def __init__(self, order_repository: OrderRepository, product_repository: ProductRepository):
        self.repository = order_repository
        self.product_repository = product_repository
        self._lock = threading.RLock()
        self._idempotency_store: Dict[str, Tuple[str, str]] = {}

    def clear_runtime_state(self) -> None:
        """Reset cached idempotency keys alongside repository storage (used in tests)."""
        with self._lock:
            self._idempotency_store.clear()

    @staticmethod
    def _payload_digest(order_data: OrderCreate) -> str:
        serialized = json.dumps(order_data.model_dump(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def create_order(self, order_data: OrderCreate, idempotency_key: Optional[str] = None) -> OrderResponse:
        """Create an order with atomic stock reservation and optional Idempotency-Key replay safety."""
        digest = self._payload_digest(order_data)

        with self._lock:
            if idempotency_key:
                existing = self._idempotency_store.get(idempotency_key)
                if existing is not None:
                    prev_digest, existing_order_id = existing
                    if prev_digest != digest:
                        raise HTTPException(
                            status_code=409,
                            detail="Idempotency-Key reused with a different order payload.",
                        )
                    replay = self.get_order(existing_order_id)
                    if replay is not None:
                        return replay

            product = self.product_repository.get(order_data.product_id)
            if not product:
                raise HTTPException(status_code=404, detail="Product not found")

            if product.stock < order_data.quantity:
                raise HTTPException(status_code=400, detail="Insufficient stock")

            order = Order(**order_data.model_dump())

            product.stock -= order_data.quantity
            updated_product = self.product_repository.update(product.id, product)
            if not updated_product:
                raise HTTPException(status_code=500, detail="Failed to update product stock")

            created_order = self.repository.create(order)
            if idempotency_key:
                self._idempotency_store[idempotency_key] = (digest, created_order.id)

            return OrderResponse(
                **created_order.model_dump(),
                product_name=product.name,
                product_sku=product.sku,
                total_price=float(round(product.price * order_data.quantity, 2)),
            )

    def get_order(self, order_id: str) -> Optional[OrderResponse]:
        """Get an order by ID with product details."""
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
            total_price=float(round(product.price * order.quantity, 2)),
        )

    def update_order_status(self, order_id: str, status: OrderStatus) -> Optional[OrderResponse]:
        """Transition order state safely and restore reserved stock on cancellation."""
        with self._lock:
            order = self.repository.get(order_id)
            if not order:
                return None

            if not self._is_valid_status_transition(order.status, status):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid status transition from {order.status} to {status}",
                )

            if status == OrderStatus.CANCELLED:
                product = self.product_repository.get(order.product_id)
                if product:
                    product.stock += order.quantity
                    self.product_repository.update(product.id, product)

            updated_order = self.repository.update_status(order_id, status)
            if not updated_order:
                return None

            return self.get_order(order_id)

    def _is_valid_status_transition(self, current: OrderStatus, new: OrderStatus) -> bool:
        """Validate order status transitions."""
        valid_transitions = {
            OrderStatus.PENDING: {OrderStatus.PAID, OrderStatus.CANCELLED},
            OrderStatus.PAID: {OrderStatus.COMPLETED, OrderStatus.CANCELLED},
            OrderStatus.COMPLETED: set(),
            OrderStatus.CANCELLED: set(),
        }
        return new in valid_transitions.get(current, set())
