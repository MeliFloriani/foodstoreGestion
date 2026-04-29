## Why

Food Store necesita un backend funcional que proporcione la infraestructura base para todos los módulos feature-first ya creados en `project-setup`. Sin una configuración centralizada de FastAPI, base de datos PostgreSQL con migraciones, manejo de errores estandarizado y seed data inicial, los módulos existentes no pueden implementar su lógica de negocio. Este change establece los cimientos técnicos sobre los cuales se construirán autenticación, autorización y el catálogo.

## What Changes

- **FastAPI App**: Configuración de la aplicación FastAPI con:
  - CORS middleware habilitado para el frontend en puerto 5173
  - Rate limiting middleware (máximo 5 intentos por IP en 15 minutos en login)
  - Registro de todos los routers de los módulos bajo prefijo `/api/v1`
  - Documentación Swagger en `/docs` y ReDoc en `/redoc`
  
- **Core Module**: Creación del paquete `backend/app/core/` con:
  - `config.py`: Lectura de variables de entorno (DATABASE_URL, SECRET_KEY, etc.)
  - `database.py`: SQLAlchemy engine, session factory, y función `get_session()` para FastAPI dependencies
  - `security.py`: Funciones de hashing de passwords (bcrypt) y generación/validación de JWT

- **Database Schema (SQLModel + Alembic)**: Creación de todas las tablas del ERD v5 via migraciones:
  - `Usuario`, `Rol`, `UsuarioRol` (M2M con roles)
  - `RefreshToken` (para rotación de tokens)
  - `DireccionEntrega` (direcciones de usuarios)
  - `Categoria`, `Producto`, `Ingrediente`
  - `ProductoCategoria` (M2M), `ProductoIngrediente` (M2M con `es_removible`)
  - `FormaPago`, `EstadoPedido`
  - `Pedido`, `DetallePedido`, `HistorialEstadoPedido`
  - `Pago`

- **Seed Data**: Carga inicial de datos necesarios:
  - 4 Roles: ADMIN (1), STOCK (2), PEDIDOS (3), CLIENT (4)
  - 6 Estados de Pedido: PENDIENTE, CONFIRMADO, EN_PREPARACIÓN, EN_CAMINO, ENTREGADO, CANCELADO
  - Formas de pago (Efectivo, Tarjeta, MercadoPago, etc.)
  - Usuario administrador inicial (admin@foodstore.com)

- **Error Handling**: Implementación de RFC 7807 para errores estandarizados:
  - Formato: `{ type, title, status, detail, instance }`
  - Exception handlers globales en FastAPI para HTTPException, RequestValidationError, etc.

- **Input Validation**: Validación y sanitización de inputs usando Pydantic v2 (ya incluido con FastAPI/SQLModel)

## Capabilities

### New Capabilities
- `backend-infrastructure`: Configuración de FastAPI app, CORS, rate limiting, registro de routers y documentación Swagger/ReDoc
- `core-module`: Paquete `core/` con config.py (variables entorno), database.py (engine + sessions), security.py (hashing + JWT)
- `database-schema`: Tablas SQLModel del ERD v5 creadas via Alembic (16 tablas total)
- `seed-data`: Scripts de carga inicial (roles, estados, formas pago, admin user)
- `error-handling`: Implementación RFC 7807 con exception handlers globales

### Modified Capabilities
*(Ninguna - es un proyecto nuevo sin specs previas)*

## Impact

- **Código**: 
  - Nuevo paquete `backend/app/core/` con 3 módulos principales
  - Configuración de `backend/main.py` con toda la infraestructura FastAPI
  - Archivos de migración Alembic en `backend/alembic/versions/`
  - Scripts de seed data en `backend/app/core/seed.py` o similar
  
- **Dependencias** (requirements.txt):
  - `fastapi`, `uvicorn[standard]`
  - `sqlmodel`, `alembic`, `psycopg2-binary` (o `asyncpg` para async)
  - `python-jose[cryptography]` (JWT), `passlib[bcrypt]` (hashing)
  - `python-dotenv` (variables entorno)
  - `slowapi` o similar (rate limiting)

- **Base de datos**: 
  - PostgreSQL requerido (configurado vía DATABASE_URL)
  - 16 tablas nuevas que sirven de base para todos los módulos feature-first
  - Seed data insertado via script posterior a migraciones

- **API**: 
  - Endpoints de todos los módulos disponibles bajo `/api/v1/{modulo}/...`
  - Documentación Swagger operativa en `/docs`
  - Formato de errores estandarizado (RFC 7807) en todas las respuestas de error
