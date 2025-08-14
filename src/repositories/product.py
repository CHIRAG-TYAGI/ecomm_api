from typing import Optional, List
from ..models.product import Product
from .base import InMemoryRepository
from fastapi import HTTPException

class ProductRepository(InMemoryRepository[Product]):
    def __init__(self):
        super().__init__()
        self.add_index('sku', unique=True)
        self.add_index('name')

    def create(self, product: Product) -> Product:
        """Create a new product with SKU uniqueness check"""
        if self.get_by_field('sku', product.sku):
            raise HTTPException(status_code=409, detail=f"Product with SKU {product.sku} already exists")
        return super().create(product)

    def get_by_sku(self, sku: str) -> Optional[Product]:
        """Get product by SKU"""
        return self.get_by_field('sku', sku)

    def search_by_name(self, name: str, skip: int = 0, limit: int | None = None) -> List[Product]:
        """Search products by name"""
        products = [p for p in self.store.values() if name.lower() in p.name.lower()]
        if limit is not None:
            return products[skip:skip + limit]
        return products[skip:]
