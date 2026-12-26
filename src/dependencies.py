from fastapi import Depends
from .services.product import ProductService
from .services.order import OrderService
from .repositories.product import ProductRepository
from .repositories.order import OrderRepository

# Repository instances
product_repo = ProductRepository()
order_repo = OrderRepository()

# Singleton service instances sharing repositories, locks, and idempotency store
product_service = ProductService(product_repo)
order_service = OrderService(order_repo, product_repo)


def get_product_service() -> ProductService:
    return product_service


def get_order_service(
    product_service: ProductService = Depends(get_product_service),
) -> OrderService:
    return order_service
