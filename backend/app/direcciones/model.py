from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class DireccionEntrega(SQLModel, table=True):
    __tablename__ = "direccion_entrega"
    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id")
    calle: str = Field(nullable=False)
    numero: str = Field(nullable=False)
    depto: Optional[str] = Field(default=None)
    comuna: str = Field(nullable=False)
    ciudad: str = Field(nullable=False)
    codigo_postal: Optional[str] = Field(default=None)
    es_principal: bool = Field(default=False)
    eliminado_en: Optional[datetime] = Field(default=None)

    usuario: "Usuario" = Relationship(back_populates="direcciones")
    pedidos: List["Pedido"] = Relationship(back_populates="direccion_entrega")
