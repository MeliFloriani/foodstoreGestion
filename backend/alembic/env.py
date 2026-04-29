from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context
from sqlmodel import SQLModel
from app.core.config import settings

# Import all SQLModel classes so that SQLModel.metadata is populated
from app.auth.model import Rol, UsuarioRol
from app.usuarios.model import Usuario
from app.refreshtokens.model import RefreshToken
from app.direcciones.model import DireccionEntrega
from app.categorias.model import Categoria
from app.ingredientes.model import Ingrediente
from app.productos.model import Producto, ProductoCategoria, ProductoIngrediente
from app.pedidos.model import Pedido, DetallePedido, HistorialEstadoPedido, EstadoPedido
from app.pagos.model import Pago, FormaPago

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target_metadata to SQLModel.metadata for autogenerate support
target_metadata = SQLModel.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode with async support."""
    # Override the URL with the one from settings
    config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
    
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    import asyncio
    asyncio.run(run_migrations_online())
