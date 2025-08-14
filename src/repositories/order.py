from typing import Optional, List
from ..models.order import Order, OrderStatus
from .base import InMemoryRepository
from datetime import datetime

class OrderRepository(InMemoryRepository[Order]):
    def __init__(self):
        super().__init__()
        self.add_index('status')
        self.add_index('product_id')

    def get_by_status(self, status: OrderStatus) -> List[Order]:
        """Get orders by status"""
        return [order for order in self.store.values() if order.status == status]

    def update_status(self, order_id: str, new_status: OrderStatus) -> Optional[Order]:
        """Update order status"""
        order = self.get(order_id)
        if order:
            order.status = new_status
            order.updated_at = datetime.now()
            return self.update(order_id, order)
        return None

    def get_by_product(self, product_id: str) -> List[Order]:
        """Get orders for a specific product"""
        return [order for order in self.store.values() if order.product_id == product_id]
