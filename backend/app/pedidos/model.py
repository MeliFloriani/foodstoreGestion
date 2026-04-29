from sqlmodel import SQLModel, Field, Relationship, Column
from sqlalchemy import ARRAY, Integer
from typing import Optional, List
from decimal import Decimal
from datetime import datetime, timezone


class EstadoPedido(SQLModel, table=True):
    __tablename__ = "estado_pedido"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(nullable=False)

    pedidos: List["Pedido"] = Relationship(back_populates="estado_pedido")
    historial: List["HistorialEstadoPedido"] = Relationship(back_populates="estado_pedido")


class Pedido(SQLModel, table=True):
    __tablename__ = "pedido"
    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id")
    direccion_entrega_id: int = Field(foreign_key="direccion_entrega.id")
    estado_pedido_id: int = Field(foreign_key="estado_pedido.id")
    forma_pago_id: int = Field(foreign_key="forma_pago.id")
    total: Decimal = Field(nullable=False)
    notas: Optional[str] = Field(default=None)
    fecha_pedido: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    usuario: "Usuario" = Relationship(back_populates="pedidos")
    direccion_entrega: "DireccionEntrega" = Relationship(back_populates="pedidos")
    estado_pedido: EstadoPedido = Relationship(back_populates="pedidos")
    forma_pago: "FormaPago" = Relationship(back_populates="pedidos")
    detalles: List["DetallePedido"] = Relationship(back_populates="pedido")
    historial_estados: List["HistorialEstadoPedido"] = Relationship(back_populates="pedido")
    pagos: List["Pago"] = Relationship(back_populates="pedido")


class DetallePedido(SQLModel, table=True):
    __tablename__ = "detalle_pedido"
    id: Optional[int] = Field(default=None, primary_key=True)
    pedido_id: int = Field(foreign_key="pedido.id")
    producto_id: int = Field(foreign_key="producto.id")
    cantidad: int = Field(nullable=False)
    precio_unitario: Decimal = Field(nullable=False)
    personalizacion: Optional[List[int]] = Field(
        default=None, sa_column=Column(ARRAY(Integer))
    )

    pedido: Pedido = Relationship(back_populates="detalles")
    producto: "Producto" = Relationship(back_populates="detalles_pedido")


class HistorialEstadoPedido(SQLModel, table=True):
    __tablename__ = "historial_estado_pedido"
    id: Optional[int] = Field(default=None, primary_key=True)
    pedido_id: int = Field(foreign_key="pedido.id")
    estado_pedido_id: int = Field(foreign_key="estado_pedido.id")
    fecha_cambio: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    notas: Optional[str] = Field(default=None)

    pedido: Pedido = Relationship(back_populates="historial_estados")
    estado_pedido: EstadoPedido = Relationship(back_populates="historial")
