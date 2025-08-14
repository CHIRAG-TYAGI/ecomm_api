from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
import uuid
from typing import Optional

class ProductBase(BaseModel):
    sku: str = Field(..., description="Unique Stock Keeping Unit")
    name: str = Field(..., min_length=1)
    price: Decimal = Field(..., gt=0)
    stock: int = Field(..., ge=0)

class ProductCreate(ProductBase):
    pass

class ProductUpdate(ProductBase):
    pass

class Product(ProductBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    model_config = ConfigDict(from_attributes=True)
