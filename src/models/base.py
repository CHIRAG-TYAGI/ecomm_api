from pydantic import BaseModel
from datetime import datetime
import uuid
from typing import Optional

class BaseEntity(BaseModel):
    id: str = str(uuid.uuid4())
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()
    
    class Config:
        from_attributes = True
