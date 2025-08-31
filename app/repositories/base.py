from typing import Any, Generic, List, Optional, Type, TypeVar
from sqlalchemy.orm import Session

# Definieren eines generischen Typs für das Modell
ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    """Basis-Repository-Klasse für CRUD-Operationen mit SQLAlchemy-Modellen."""

    def __init__(self, model: Type[ModelType]):
        """
        Initialisiert das Repository mit dem zugehörigen SQLAlchemy-Modell.
        
        Args:
            model: Das SQLAlchemy-Modell, mit dem das Repository arbeitet
        """
        self.model = model

    def create(self, db: Session, obj_in: Any) -> ModelType:
        """
        Erstellt einen neuen Datensatz in der Datenbank.
        
        Args:
            db: SQLAlchemy-Session für die Datenbankoperation
            obj_in: Daten für das neue Objekt (kann ein Dict oder Pydantic-Modell sein)
        
        Returns:
            Das neu erstellte Modell-Objekt
        """
        if isinstance(obj_in, dict):
            create_data = obj_in
        else:
            create_data = obj_in.dict(exclude_unset=True)
            
        db_obj = self.model(**create_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get(self, db: Session, id: Any) -> Optional[ModelType]:
        """
        Holt einen einzelnen Datensatz anhand seiner ID.
        
        Args:
            db: SQLAlchemy-Session für die Datenbankoperation
            id: ID des gesuchten Datensatzes
        
        Returns:
            Das gefundene Modell-Objekt oder None
        """
        return db.query(self.model).filter(self.model.id == id).first()

    def get_multi(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """
        Holt mehrere Datensätze mit Paginierung.
        
        Args:
            db: SQLAlchemy-Session für die Datenbankoperation
            skip: Anzahl der zu überspringenden Datensätze
            limit: Maximale Anzahl zurückgegebener Datensätze
        
        Returns:
            Liste von Modell-Objekten
        """
        return db.query(self.model).offset(skip).limit(limit).all()

    def update(
        self,
        db: Session,
        *,
        db_obj: ModelType,
        obj_in: Any
    ) -> ModelType:
        """
        Aktualisiert einen vorhandenen Datensatz.
        
        Args:
            db: SQLAlchemy-Session für die Datenbankoperation
            db_obj: Das zu aktualisierende Datenbankobjekt
            obj_in: Aktualisierungsdaten (kann ein Dict oder Pydantic-Modell sein)
        
        Returns:
            Das aktualisierte Modell-Objekt
        """
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)
            
        for field in update_data:
            if hasattr(db_obj, field):
                setattr(db_obj, field, update_data[field])
                
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def delete(self, db: Session, *, id: Any) -> ModelType:
        """
        Löscht einen Datensatz anhand seiner ID.
        
        Args:
            db: SQLAlchemy-Session für die Datenbankoperation
            id: ID des zu löschenden Datensatzes
        
        Returns:
            Das gelöschte Modell-Objekt
        """
        obj = db.query(self.model).get(id)
        db.delete(obj)
        db.commit()
        return obj