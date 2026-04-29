from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from decimal import Decimal
from datetime import datetime


class ProductoCategoria(SQLModel, table=True):
    __tablename__ = "producto_categoria"
    producto_id: Optional[int] = Field(
        default=None, foreign_key="producto.id", primary_key=True
    )
    categoria_id: Optional[int] = Field(
        default=None, foreign_key="categoria.id", primary_key=True
    )
    categoria: Optional["Categoria"] = Relationship(back_populates="productos_links")
    producto: Optional["Producto"] = Relationship(back_populates="categorias_links")


class ProductoIngrediente(SQLModel, table=True):
    __tablename__ = "producto_ingrediente"
    producto_id: Optional[int] = Field(
        default=None, foreign_key="producto.id", primary_key=True
    )
    ingrediente_id: Optional[int] = Field(
        default=None, foreign_key="ingrediente.id", primary_key=True
    )
    es_removible: bool = Field(default=True)
    ingrediente: Optional["Ingrediente"] = Relationship(back_populates="productos_links")
    producto: Optional["Producto"] = Relationship(back_populates="ingredientes_links")


class Producto(SQLModel, table=True):
    __tablename__ = "producto"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(nullable=False)
    descripcion: Optional[str] = Field(default=None)
    precio: Decimal = Field(nullable=False)
    stock: int = Field(default=0)
    imagen_url: Optional[str] = Field(default=None)
    disponible: bool = Field(default=True)
    eliminado_en: Optional[datetime] = Field(default=None)

    # Relationships
    categorias_links: List[ProductoCategoria] = Relationship(back_populates="producto")
    ingredientes_links: List[ProductoIngrediente] = Relationship(back_populates="producto")
    detalles_pedido: List["DetallePedido"] = Relationship(back_populates="producto")
