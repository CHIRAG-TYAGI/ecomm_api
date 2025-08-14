from typing import List, Optional
from fastapi import HTTPException
from ..models.product import Product, ProductCreate, ProductUpdate
from ..repositories.product import ProductRepository

class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def create_product(self, product_data: ProductCreate) -> Product:
        """Create a new product"""
        product = Product(**product_data.model_dump())
        return self.repository.create(product)

    def get_product(self, product_id: str) -> Optional[Product]:
        """Get a product by ID"""
        return self.repository.get(product_id)

    def list_products(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """List all products with pagination"""
        return self.repository.list_all(skip=skip, limit=limit)

    def search_products_by_name(self, name: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Search products by name"""
        return self.repository.search_by_name(name, skip=skip, limit=limit)

    def update_product(self, product_id: str, product_data: ProductUpdate) -> Optional[Product]:
        """Update a product"""
        current_product = self.repository.get(product_id)
        if not current_product:
            return None

        updated_product = Product(
            id=current_product.id,
            created_at=current_product.created_at,
            **product_data.model_dump()
        )
        return self.repository.update(product_id, updated_product)

    def delete_product(self, product_id: str) -> bool:
        """Delete a product"""
        return self.repository.delete(product_id)

    def update_stock(self, product_id: str, quantity: int) -> Optional[Product]:
        """Update product stock (atomic operation)"""
        product = self.repository.get(product_id)
        if not product:
            return None
        
        if product.stock < quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")
        
        product.stock -= quantity
        return self.repository.update(product_id, product)
