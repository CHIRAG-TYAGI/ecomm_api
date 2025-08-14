from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
import uuid

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"

class OrderBase(BaseModel):
    product_id: str
    quantity: int = Field(..., gt=0)

class OrderCreate(OrderBase):
    pass

class OrderUpdate(BaseModel):
    status: OrderStatus

class Order(OrderBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    model_config = ConfigDict(from_attributes=True)

class OrderResponse(Order):
    product_name: str
    product_sku: str
    total_price: float
