from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from decimal import Decimal
from datetime import datetime


class FormaPago(SQLModel, table=True):
    __tablename__ = "forma_pago"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(nullable=False)

    pedidos: List["Pedido"] = Relationship(back_populates="forma_pago")
    pagos: List["Pago"] = Relationship(back_populates="forma_pago")


class Pago(SQLModel, table=True):
    __tablename__ = "pago"
    id: Optional[int] = Field(default=None, primary_key=True)
    pedido_id: int = Field(foreign_key="pedido.id")
    forma_pago_id: int = Field(foreign_key="forma_pago.id")
    monto: Decimal = Field(nullable=False)
    estado: str = Field(nullable=False)
    id_pago_externo: Optional[str] = Field(default=None)
    fecha_pago: Optional[datetime] = Field(default=None)

    pedido: Pedido = Relationship(back_populates="pagos")
    forma_pago: FormaPago = Relationship(back_populates="pagos")
