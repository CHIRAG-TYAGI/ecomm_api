from fastapi import FastAPI, HTTPException, Depends, APIRouter
from typing import List, Optional
from ..models.product import Product, ProductCreate, ProductUpdate
from ..services.product import ProductService
from ..dependencies import get_product_service

router = APIRouter(
    prefix="/products",
    tags=["products"]
)

@router.post("/", response_model=Product, status_code=201)
async def create_product(
    product: ProductCreate,
    service: ProductService = Depends(get_product_service)
):
    try:
        return service.create_product(product)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException as e:
        raise e

@router.get("/", response_model=List[Product])
async def list_products(
    skip: int = 0,
    limit: int = 100,
    name: Optional[str] = None,
    service: ProductService = Depends(get_product_service)
):
    if name:
        return service.search_products_by_name(name, skip, limit)
    return service.list_products(skip, limit)

@router.get("/{product_id}", response_model=Product)
async def get_product(product_id: str, service: ProductService = Depends(get_product_service)):
    product = service.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.put("/{product_id}", response_model=Product)
async def update_product(
    product_id: str,
    product_update: ProductUpdate,
    service: ProductService = Depends(get_product_service)
):
    try:
        product = service.update_product(product_id, product_update)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{product_id}", status_code=204)
async def delete_product(product_id: str, service: ProductService = Depends(get_product_service)):
    if not service.delete_product(product_id):
        raise HTTPException(status_code=404, detail="Product not found")
