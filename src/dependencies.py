from fastapi import Depends
from .services.product import ProductService
from .services.order import OrderService
from .repositories.product import ProductRepository
from .repositories.order import OrderRepository

# Repository instances
product_repo = ProductRepository()
order_repo = OrderRepository()

# Service instances with shared repositories
product_service = ProductService(product_repo)
order_service = OrderService(order_repo, product_repo)

# Dependency injection
def get_product_service():
    return product_service

def get_order_service(
    product_service: ProductService = Depends(get_product_service)
):
    return OrderService(order_repo, product_service.repository)
