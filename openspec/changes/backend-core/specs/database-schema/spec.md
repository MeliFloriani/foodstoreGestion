## ADDED Requirements

### Requirement: SQLModel table definitions for all ERD v5 entities
The system SHALL define SQLModel classes for all 16 entities in the ERD v5: Usuario, Rol, UsuarioRol, RefreshToken, DireccionEntrega, Categoria, Producto, Ingrediente, ProductoCategoria, ProductoIngrediente, FormaPago, EstadoPedido, Pedido, DetallePedido, HistorialEstadoPedido, Pago.

#### Scenario: Usuario table creation
- **WHEN** Alembic migration runs
- **THEN** `usuario` table is created with columns: `id` (PK, auto-increment), `nombre` (str, not null), `email` (str, unique, not null), `password_hash` (str, not null), `telefono` (str, nullable), `fecha_registro` (datetime, default now), `activo` (bool, default True), `eliminado_en` (datetime, nullable, for soft delete)

#### Scenario: Rol table creation
- **WHEN** Alembic migration runs
- **THEN** `rol` table is created with columns: `id` (PK, auto-increment), `nombre` (str, unique, not null, e.g., 'ADMIN', 'CLIENT')

#### Scenario: UsuarioRol many-to-many table
- **WHEN** Alembic migration runs
- **THEN** `usuario_rol` table is created with columns: `usuario_id` (FK to usuario.id), `rol_id` (FK to rol.id), composite primary key (`usuario_id`, `rol_id`)

#### Scenario: RefreshToken table creation
- **WHEN** Alembic migration runs
- **THEN** `refresh_token` table is created with columns: `id` (PK, auto-increment), `usuario_id` (FK to usuario.id), `token` (str, unique, not null), `expires_at` (datetime, not null), `revocado_en` (datetime, nullable), `created_at` (datetime, default now)

#### Scenario: DireccionEntrega table creation
- **WHEN** Alembic migration runs
- **THEN** `direccion_entrega` table is created with columns: `id` (PK, auto-increment), `usuario_id` (FK to usuario.id), `calle` (str, not null), `numero` (str, not null), `depto` (str, nullable), `comuna` (str, not null), `ciudad` (str, not null), `codigo_postal` (str, nullable), `es_principal` (bool, default False), `eliminado_en` (datetime, nullable)

#### Scenario: Categoria table creation (hierarchical)
- **WHEN** Alembic migration runs
- **THEN** `categoria` table is created with columns: `id` (PK, auto-increment), `nombre` (str, not null), `parent_id` (FK to categoria.id, nullable, for hierarchical categories), `eliminado_en` (datetime, nullable)

#### Scenario: Producto table creation
- **WHEN** Alembic migration runs
- **THEN** `producto` table is created with columns: `id` (PK, auto-increment), `nombre` (str, not null), `descripcion` (str, nullable), `precio` (Numeric/Decimal, not null), `stock` (int, default 0), `imagen_url` (str, nullable), `disponible` (bool, default True), `eliminado_en` (datetime, nullable)

#### Scenario: Ingrediente table creation
- **WHEN** Alembic migration runs
- **THEN** `ingrediente` table is created with columns: `id` (PK, auto-increment), `nombre` (str, not null), `es_alergeno` (bool, default False), `eliminado_en` (datetime, nullable)

#### Scenario: ProductoCategoria many-to-many table
- **WHEN** Alembic migration runs
- **THEN** `producto_categoria` table is created with columns: `producto_id` (FK to producto.id), `categoria_id` (FK to categoria.id), composite primary key

#### Scenario: ProductoIngrediente many-to-many with attribute
- **WHEN** Alembic migration runs
- **THEN** `producto_ingrediente` table is created with columns: `producto_id` (FK to producto.id), `ingrediente_id` (FK to ingrediente.id), `es_removible` (bool, default True), composite primary key

#### Scenario: FormaPago table creation
- **WHEN** Alembic migration runs
- **THEN** `forma_pago` table is created with columns: `id` (PK, auto-increment), `nombre` (str, not null, e.g., 'EFECTIVO', 'TARJETA', 'MERCADOPAGO')

#### Scenario: EstadoPedido table creation
- **WHEN** Alembic migration runs
- **THEN** `estado_pedido` table is created with columns: `id` (PK, auto-increment), `nombre` (str, not null, e.g., 'PENDIENTE', 'CONFIRMADO', 'EN_PREPARACION', 'EN_CAMINO', 'ENTREGADO', 'CANCELADO')

#### Scenario: Pedido table creation
- **WHEN** Alembic migration runs
- **THEN** `pedido` table is created with columns: `id` (PK, auto-increment), `usuario_id` (FK to usuario.id), `direccion_entrega_id` (FK to direccion_entrega.id), `estado_pedido_id` (FK to estado_pedido.id), `forma_pago_id` (FK to forma_pago.id), `total` (Numeric/Decimal, not null), `notas` (str, nullable), `fecha_pedido` (datetime, default now)

#### Scenario: DetallePedido table creation
- **WHEN** Alembic migration runs
- **THEN** `detalle_pedido` table is created with columns: `id` (PK, auto-increment), `pedido_id` (FK to pedido.id), `producto_id` (FK to producto.id), `cantidad` (int, not null), `precio_unitario` (Numeric/Decimal, not null), `personalizacion` (ARRAY of integers, nullable, stores removed ingrediente_ids)

#### Scenario: HistorialEstadoPedido table creation
- **WHEN** Alembic migration runs
- **THEN** `historial_estado_pedido` table is created with columns: `id` (PK, auto-increment), `pedido_id` (FK to pedido.id), `estado_pedido_id` (FK to estado_pedido.id), `fecha_cambio` (datetime, default now), `notas` (str, nullable)

#### Scenario: Pago table creation
- **WHEN** Alembic migration runs
- **THEN** `pago` table is created with columns: `id` (PK, auto-increment), `pedido_id` (FK to pedido.id), `forma_pago_id` (FK to forma_pago.id), `monto` (Numeric/Decimal, not null), `estado` (str, not null, e.g., 'PENDIENTE', 'APROBADO', 'RECHAZADO'), `id_pago_externo` (str, nullable, e.g., MercadoPago preference_id), `fecha_pago` (datetime, nullable)

### Requirement: Alembic migrations for schema creation
The system SHALL use Alembic to generate and apply migrations that create all the above tables.

#### Scenario: Initial migration generation
- **WHEN** `alembic revision --autogenerate -m "Initial schema"` is run
- **THEN** a new migration file is created in `alembic/versions/`
- **THEN** the migration file contains `upgrade()` with `CREATE TABLE` for all 16 tables
- **THEN** the migration file contains `downgrade()` with `DROP TABLE` for all tables

#### Scenario: Migration application
- **WHEN** `alembic upgrade head` is run against a PostgreSQL database
- **THEN** all 16 tables are created in the database
- **THEN** `alembic_version` table is created and updated with the latest migration

#### Scenario: Migration rollback
- **WHEN** `alembic downgrade -1` is run
- **THEN** the last migration is rolled back (tables dropped)
- **THEN** `alembic_version` table reflects the previous migration

### Requirement: SQLModel relationships defined
The system SHALL define SQLModel relationships (back_populates or links) between related tables.

#### Scenario: Usuario has many RefreshTokens
- **WHEN** a Usuario instance is queried with `refresh_tokens`
- **THEN** it returns all RefreshToken records for that user

#### Scenario: Pedido has many DetallePedido
- **WHEN** a Pedido instance is queried with `detalles`
- **THEN** it returns all DetallePedido records for that order

#### Scenario: Producto has many Ingredientes through ProductoIngrediente
- **WHEN** a Producto instance is queried with `ingredientes`
- **THEN** it returns all related Ingrediente records with `es_removible` attribute from the intermediate table

### Requirement: Soft delete fields
The system SHALL include `eliminado_en` (datetime, nullable) fields in entities that support soft delete: Usuario, DireccionEntrega, Categoria, Producto, Ingrediente.

#### Scenario: Soft delete field presence
- **WHEN** querying the `producto` table schema
- **THEN** it contains an `eliminado_en` column of type datetime (nullable)

#### Scenario: Soft delete filters
- **WHEN** querying active products with `session.exec(select(Producto).where(Producto.eliminado_en == None))`
- **THEN** only products with `eliminado_en IS NULL` are returned
