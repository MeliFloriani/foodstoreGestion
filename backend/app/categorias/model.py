from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class Categoria(SQLModel, table=True):
    __tablename__ = "categoria"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(nullable=False)
    parent_id: Optional[int] = Field(default=None, foreign_key="categoria.id")
    eliminado_en: Optional[datetime] = Field(default=None)

    # Self-referencing relationship for hierarchical categories
    children: List["Categoria"] = Relationship(
        back_populates="parent",
        sa_relationship_kwargs={"remote_side": "Categoria.id"}
    )
    parent: Optional["Categoria"] = Relationship(
        back_populates="children",
        sa_relationship_kwargs={"remote_side": "Categoria.id"}
    )

    # Relationship to productos via intermediate table
    productos_links: List["ProductoCategoria"] = Relationship(back_populates="categoria")
