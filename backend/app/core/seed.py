from app.core.database import async_session_factory
from app.core.security import hash_password
from sqlmodel import select
from app.auth.model import Rol
from app.pedidos.model import EstadoPedido
from app.pagos.model import FormaPago
from app.usuarios.model import Usuario
from app.auth.model import UsuarioRol


async def seed_data():
    async with async_session_factory() as session:
        # Check and insert roles (must match docs/CHANGES.md)
        roles = ["ADMIN", "STOCK", "PEDIDOS", "CLIENT"]
        for rol_name in roles:
            result = await session.exec(select(Rol).where(Rol.nombre == rol_name))
            if not result.first():
                session.add(Rol(nombre=rol_name))

        # Check and insert order states
        estados = ["PENDIENTE", "CONFIRMADO", "EN_PREPARACION", "EN_CAMINO", "ENTREGADO", "CANCELADO"]
        for estado_name in estados:
            result = await session.exec(select(EstadoPedido).where(EstadoPedido.nombre == estado_name))
            if not result.first():
                session.add(EstadoPedido(nombre=estado_name))

        # Check and insert payment methods
        formas_pago = ["EFECTIVO", "TARJETA", "MERCADOPAGO", "TRANSFERENCIA"]
        for forma_name in formas_pago:
            result = await session.exec(select(FormaPago).where(FormaPago.nombre == forma_name))
            if not result.first():
                session.add(FormaPago(nombre=forma_name))

        # Commit roles, states, and payment methods first to get IDs
        await session.commit()

        # Check and insert admin user
        admin_email = "admin@foodstore.com"
        result = await session.exec(select(Usuario).where(Usuario.email == admin_email))
        admin_user = result.first()

        if not admin_user:
            admin_user = Usuario(
                nombre="Admin",
                email=admin_email,
                password_hash=hash_password("admin123"),  # Change in production!
                activo=True,
            )
            session.add(admin_user)
            await session.commit()
            await session.refresh(admin_user)

        # Assign ADMIN role to admin user if not already assigned
        result = await session.exec(select(Rol).where(Rol.nombre == "ADMIN"))
        admin_rol = result.first()

        if admin_rol:
            result = await session.exec(
                select(UsuarioRol).where(
                    UsuarioRol.usuario_id == admin_user.id,
                    UsuarioRol.rol_id == admin_rol.id,
                )
            )
            if not result.first():
                session.add(UsuarioRol(usuario_id=admin_user.id, rol_id=admin_rol.id))

        await session.commit()
        print("Seed data inserted successfully")


if __name__ == "__main__":
    import asyncio
    asyncio.run(seed_data())
