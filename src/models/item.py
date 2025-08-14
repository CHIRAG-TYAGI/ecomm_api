from models.base import BaseEntity

class Item(BaseEntity):
    name: str
    description: str | None = None
    
class ItemCreate(BaseModel):
    name: str
    description: str | None = None
    
class ItemUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
