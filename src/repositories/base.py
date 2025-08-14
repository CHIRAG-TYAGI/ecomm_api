from typing import Dict, Optional, List, TypeVar, Generic
from datetime import datetime

T = TypeVar('T')

class InMemoryRepository(Generic[T]):
    def __init__(self):
        self.store: Dict[str, T] = {}
        self._indices: Dict[str, Dict[str, str]] = {}  # field_name -> {field_value -> id}

    def add_index(self, field_name: str, unique: bool = False):
        """Add an index for a field"""
        self._indices[field_name] = {}

    def _update_index(self, item_id: str, item: T):
        """Update indices for an item"""
        for field_name in self._indices:
            field_value = getattr(item, field_name, None)
            if field_value is not None:
                self._indices[field_name][str(field_value)] = item_id

    def _remove_from_indices(self, item_id: str, item: T):
        """Remove item from indices"""
        for field_name in self._indices:
            field_value = getattr(item, field_name, None)
            if field_value is not None:
                self._indices[field_name].pop(str(field_value), None)

    def create(self, item: T) -> T:
        """Create a new item"""
        item_id = getattr(item, 'id')
        self.store[item_id] = item
        self._update_index(item_id, item)
        return item

    def get(self, item_id: str) -> Optional[T]:
        """Get item by id"""
        return self.store.get(item_id)

    def get_by_field(self, field_name: str, value: str) -> Optional[T]:
        """Get item by indexed field"""
        if field_name not in self._indices:
            raise ValueError(f"No index for field {field_name}")
        item_id = self._indices[field_name].get(str(value))
        return self.store.get(item_id) if item_id else None

    def list_all(self, skip: int = 0, limit: int | None = None) -> List[T]:
        """List all items with pagination"""
        items = list(self.store.values())
        if limit is not None:
            return items[skip:skip + limit]
        return items[skip:]

    def update(self, item_id: str, item: T) -> Optional[T]:
        """Update an item"""
        if item_id in self.store:
            old_item = self.store[item_id]
            self._remove_from_indices(item_id, old_item)
            if hasattr(item, 'updated_at'):
                setattr(item, 'updated_at', datetime.now())
            self.store[item_id] = item
            self._update_index(item_id, item)
            return item
        return None

    def delete(self, item_id: str) -> bool:
        """Delete an item"""
        if item_id in self.store:
            item = self.store[item_id]
            self._remove_from_indices(item_id, item)
            del self.store[item_id]
            return True
        return False
