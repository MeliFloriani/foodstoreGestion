from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class Rol(SQLModel, table=True):
    __tablename__ = "rol"
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(unique=True, nullable=False)
    usuarios: List["UsuarioRol"] = Relationship(back_populates="rol")


class UsuarioRol(SQLModel, table=True):
    __tablename__ = "usuario_rol"
    usuario_id: Optional[int] = Field(
        default=None, foreign_key="usuario.id", primary_key=True
    )
    rol_id: Optional[int] = Field(
        default=None, foreign_key="rol.id", primary_key=True
    )
    rol: Optional[Rol] = Relationship(back_populates="usuarios")
    usuario: Optional["Usuario"] = Relationship(back_populates="roles_links")
