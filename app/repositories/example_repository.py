# app/repositories/example_repository.py
import threading
from typing import Dict, List, Optional

class ExampleModel:
    """
    Represents an example domain model with an identifier and data.
    
    Attributes:
        id: Unique identifier for the model instance.
        data: Arbitrary data associated with the model.
    """
    def __init__(self, id: str, data: str):
        self.id = id
        self.data = data

class ExampleRepository:
    """
    Repository pattern implementation for ExampleModel providing CRUD operations.
    Uses an in-memory storage with thread-safe access.
    """
    # Shared in-memory storage across repository instances
    _storage: Dict[str, ExampleModel] = {}
    # Thread lock for concurrent access synchronization
    _lock = threading.Lock()

    def create(self, item: ExampleModel) -> ExampleModel:
        """
        Creates a new model instance in the repository.
        
        Args:
            item: Model instance to create.
            
        Returns:
            The created model instance.
        """
        with self._lock:
            self._storage[item.id] = item
        return item

    def read_all(self) -> List[ExampleModel]:
        """
        Retrieves all model instances from the repository.
        
        Returns:
            List of all model instances.
        """
        with self._lock:
            return list(self._storage.values())

    def read_by_id(self, id: str) -> Optional[ExampleModel]:
        """
        Retrieves a model instance by its identifier.
        
        Args:
            id: Identifier of the model to retrieve.
            
        Returns:
            The model instance if found, otherwise None.
        """
        with self._lock:
            return self._storage.get(id)

    def update(self, item: ExampleModel) -> Optional[ExampleModel]:
        """
        Updates an existing model instance.
        
        Args:
            item: Updated model instance.
            
        Returns:
            The updated model if found and updated, otherwise None.
        """
        with self._lock:
            if item.id in self._storage:
                self._storage[item.id] = item
                return item
        return None

    def delete(self, id: str) -> bool:
        """
        Deletes a model instance by its identifier.
        
        Args:
            id: Identifier of the model to delete.
            
        Returns:
            True if the model was deleted, False if not found.
        """
        with self._lock:
            if id in self._storage:
                del self._storage[id]
                return True
        return False