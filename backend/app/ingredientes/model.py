from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class Ingrediente(SQLModel, table=True):
    __tablename__ = "ingrediente"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(nullable=False)
    es_alergeno: bool = Field(default=False)
    eliminado_en: Optional[datetime] = Field(default=None)

    # Relationship to productos via intermediate table
    productos_links: List["ProductoIngrediente"] = Relationship(back_populates="ingrediente")
