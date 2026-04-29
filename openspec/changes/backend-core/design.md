## Context

Food Store es una aplicación de delivery de comida que ya completó su fase de `project-setup` (Change 01). En ese change se crearon 10 módulos feature-first en `backend/app/` (auth, usuarios, productos, categorias, ingredientes, pedidos, pagos, direcciones, admin, refreshtokens), cada uno con su estructura de model/schemas/repository/service/router.

**Estado actual**: Los módulos existen pero están vacíos (solo comentarios). No hay configuración de FastAPI, no hay conexión a base de datos, no hay migraciones, y no hay manejo de errores. Este change (`backend-core`) debe proporcionar toda la infraestructura base.

**Restricciones técnicas**:
- Stack definido: FastAPI + SQLModel + PostgreSQL + Alembic
- Los modelos en cada módulo deben seguir la estructura SQLModel
- El frontend corre en puerto 5173 (Vite), debe estar habilitado en CORS
- Formato de errores debe seguir RFC 7807 (estándar de IETF)
- Seed data debe incluir roles, estados de pedido, y usuario admin

## Goals / Non-Goals

**Goals:**
- Configurar FastAPI app con middlewares (CORS, rate limiting), registro de routers, y documentación Swagger/ReDoc
- Crear módulo `core/` con configuración (env vars), database (engine/session), y security (JWT/hashing)
- Implementar todas las tablas del ERD v5 usando SQLModel + Alembic migrations (async)
- Cargar seed data inicial (roles, estados, formas pago, admin)
- Implementar manejo global de errores con formato RFC 7807
- Validación de inputs con Pydantic v2 (integrado en FastAPI/SQLModel)

**Non-Goals:**
- Implementar lógica de negocio en los módulos feature-first (eso viene en changes posteriores)
- Crear endpoints de autenticación completos (eso es Change 05: authentication)
- Implementar Unit of Work o BaseRepository (eso es Change 03: backend-patterns)
- Configurar frontend (eso es Change 04: frontend-core)
- Implementar APIs de productos, pedidos, etc. (vienen en sus respectivos changes)

## Decisions

### 1. SQLModel para ORM y Pydantic schemas
**Decisión**: Usar SQLModel en lugar de SQLAlchemy + Pydantic separados.

**Justificación**:
- SQLModel unifica SQLAlchemy (ORM) y Pydantic (validación) en una sola clase
- Menos código duplicado: el modelo es tanto tabla de BD como schema de API
- Creado por Sebastián Ramírez (mismo creador de FastAPI), integración nativa
- Tipado fuerte con Python type hints

**Alternativas consideradas**:
- *SQLAlchemy + Pydantic separados*: Más flexible pero duplica código (dos clases por entidad)
- *Django ORM*: No se integra bien con FastAPI, demasiado "baterías incluidas"

### 2. Async para base de datos (SQLModel + asyncpg)
**Decisión**: Usar **Async** para toda la capa de base de datos (engine, sessions, endpoints).

**Justificación**:
- Los módulos feature-first están **vacíos** (solo comentarios), no hay código previo que migrar
- FastAPI recomienda async para operaciones I/O intensivas (base de datos)
- SQLModel soporta async nativamente con `create_async_engine` y `AsyncSession`
- El siguiente change (**backend-patterns**) implementa Unit of Work con `async with`, lo cual encaja perfecto
- Mejor performance bajo carga con el event loop de asyncio

**Configuración técnica**:
- `DATABASE_URL` debe usar driver async: `postgresql+asyncpg://user:pass@localhost/foodstore`
- `alembic/env.py` requiere configuración especial para async:
  - Importar `from sqlalchemy.ext.asyncio import AsyncEngine`
  - Usar `async_engine_from_config()` en lugar de `engine_from_config()`
  - Usar `pool.NullPool` para evitar conflictos con el event loop
  - En `run_migrations_online()`, usar `await connection.run_sync(do_run_migrations)`
- En `database.py`: `create_async_engine()`, `sessionmaker(class_=AsyncSession)`

**Alternativas consideradas**:
- *Sync (create_engine + Session)*: Más simple, pero no aprovecha el async de FastAPI y complica el UoW futuro

### 3. Alembic para migraciones de base de datos
**Decisión**: Usar Alembic (vía SQLModel) para migraciones en lugar de `create_all()`.

**Justificación**:
- `create_all()` solo funciona en desarrollo inicial, no maneja cambios incrementales
- Alembic permite migraciones versionadas y reversibles (rollback)
- Es el estándar para SQLAlchemy/SQLModel
- Permite trabajar en equipo: cada cambio de schema es una migración con su propio archivo

**Alternativas consideradas**:
- *SQLModel `create_all()`*: Solo para prototipos, no producción
- *No migraciones (schema drops/recreate)*: Pierde datos, inaceptable

### 4. JWT (JSON Web Tokens) para autenticación
**Decisión**: Usar JWT firmados con HS256 (HMAC + SHA-256) para autenticación stateless. Usar librería **`python-jose`**.

**Justificación**:
- No requiere almacenar sesiones en BD (stateless)
- Funciona bien con SPAs (React) y móviles
- Estándar ampliamente adoptado, librerías maduras (`python-jose`)
- `python-jose` es el recomendado por la **documentación oficial de FastAPI** para JWT
- Soporta JWKS (JSON Web Key Set) si en el futuro escalamos a microservicios
- Permite refresh tokens para seguridad adicional

**Detalles técnicos**:
- Access token: expira en 30 minutos (firmado con SECRET_KEY)
- Refresh token: expira en 7 días (almacenado en BD en tabla `RefreshToken`)
- Rotación de refresh tokens: al usar uno, se emite uno nuevo y el anterior se revoca

**Alternativas consideradas**:
- *PyJWT*: Más simple, pero no soporta JWKS nativamente, `python-jose` es lo que usa el ecosistema FastAPI estándar
- *Sesiones con cookies*: Requiere almacenamiento en servidor, no ideal para APIs stateless
- *OAuth2 completo (con proveedores externos)*: Demasiado complejo para esta fase inicial

### 5. bcrypt para hashing de passwords
**Decisión**: Usar bcrypt vía `passlib[bcrypt]` para hashear contraseñas.

**Justificación**:
- Algoritmo de hashing diseñado específicamente para passwords (lento intencionalmente, resiste ataques de fuerza bruta)
- Cost factor configurable (usaremos 12+, mínimo 10 según CHANGES.md)
- Salts aleatorios automáticos
- Estándar de la industria

**Alternativas consideradas**:
- *SHA-256/MD5*: NO, son algoritmos de hash rápido, vulnerables a rainbow tables
- *Argon2*: Más moderno pero menos soportado, bcrypt es suficiente

### 6. Manejo de errores RFC 7807
**Decisión**: Implementar RFC 7807 (Problem Details for HTTP APIs) como formato estándar de errores.

**Justificación**:
- Estándar IETF (RFC 7807) para APIs HTTP
- Formato consistente: `{ type, title, status, detail, instance }`
- Facilita debugging: `instance` apunta al request ID o trace
- Fácil de parsear por clientes (frontend)

**Implementación**:
- Exception handlers globales en FastAPI para:
  - `HTTPException` → RFC 7807 format
  - `RequestValidationError` (Pydantic) → RFC 7807 con errores de validación en `detail`
  - Excepciones custom (ej. `BusinessError`, `NotFoundError`) → mapeo a códigos HTTP apropiados
- Content-Type: `application/problem+json` (según RFC)
- Middleware opcional para capturar excepciones no manejadas (500) y devolver formato RFC 7807

**Alternativas consideradas**:
- *Formato de error propio*: No estandarizado, difícil de integrar con otras herramientas
- *Solo mensajes de texto plano*: Pobre para debugging y para el frontend

### 7. Rate Limiting en endpoints sensibles
**Decisión**: Implementar rate limiting de 5 intentos por IP en 15 minutos para el endpoint de login.

**Justificación**:
- Protege contra ataques de fuerza bruta (brute force) en login
- Basado en IP, no en usuario (porque el atacante puede probar múltiples usuarios)
- Uso de `slowapi` (basado en `limits`) que se integra con FastAPI como middleware
- Almacenamiento en memoria para desarrollo, Redis para producción

**Detalles técnicos**:
- Decorador `@limiter.limit("5/15minutes")` en endpoint de login (o configuración global)
- Respuesta 429 (Too Many Requests) con header `Retry-After`
- Formato RFC 7807 para el error 429

**Alternativas consideradas**:
- *Rate limiting a nivel de reverse proxy (nginx)*: Bueno para producción, pero queremos control en la app
- *Sin rate limiting*: Vulnerable a ataques de fuerza bruta

### 8. Estructura del módulo `core/`
**Decisión**: Centralizar configuración, database y security en `backend/app/core/`.

**Justificación**:
- Separación clara de responsabilidades (SRP)
- `config.py`: Una sola fuente de verdad para variables de entorno (DATABASE_URL, SECRET_KEY, etc.)
- `database.py`: Lógica de conexión a BD aislada, fácil de mockear en tests
- `security.py`: Funciones de criptografía reutilizables en todos los módulos
- `seed.py`: Script de carga inicial de datos (roles, estados, admin)

**Estructura**:
```
backend/app/
├── core/
│   ├── __init__.py
│   ├── config.py       # Pydantic BaseSettings para env vars
│   ├── database.py     # SQLModel async engine, AsyncSession, get_session()
│   ├── security.py     # JWT create/verify (python-jose), password hash/verify (bcrypt)
│   └── seed.py        # Seed data script (roles, estados, formas pago, admin)
├── auth/
├── usuarios/
... (otros módulos)
└── main.py             # FastAPI app, middlewares, registro de routers
```

### 9. Soft Delete: Campo `eliminado_en` manual
**Decisión**: Usar un campo `eliminado_en` (datetime, nullable) en las entidades que lo requieran, manejado manualmente (sin librerías externas).

**Justificación**:
- El `docs/CHANGES.md` especifica: *"`get_by_id` y `list_all` excluyen registros con `eliminado_en IS NOT NULL`"*
- Solución simple, sin dependencias extra (evita `sqlalchemy-softdelete`)
- Es explícito: el código dice `session.exec(select(Model).where(Model.eliminado_en == None))`
- En el change `backend-patterns` crearemos un `BaseRepository` que centralice este filtro automáticamente

**Entidades con soft delete**:
- `Usuario`, `DireccionEntrega`, `Categoria`, `Producto`, `Ingrediente`

**Alternativas consideradas**:
- *Librería `sqlalchemy-softdelete`*: Automática, pero agrega dependencia y "magia" que complica el debugging

### 10. Seed Data en `backend/app/core/seed.py`
**Decisión**: Colocar el script de seed data en `backend/app/core/seed.py` y ejecutarlo como módulo: `python -m app.core.seed`.

**Justificación**:
- Consistente: el módulo `core/` ya tiene config, database, y security
- Simple de correr en desarrollo y CI/CD
- No requiere crear entry points complejos (tipo `python manage.py seed`)
- El script usa `get_session()` de `database.py` y envuelve inserciones en una transacción
- Idempotente: verifica existencia antes de insertar (no duplica datos)

**Alternativas consideradas**:
- *Comando CLI tipo `python manage.py seed`*: Requiere configurar `setup.py` o `pyproject.toml` con entry points
- *Endpoint de API `/api/v1/admin/seed`*: Malísima idea, expone datos a la red

### 11. M2M con atributos: Tablas intermedias explícitas
**Decisión**: Para relaciones many-to-many (M2M) con atributos (ej. `ProductoIngrediente` con `es_removible`), usar **tablas intermedias explícitas como modelos SQLModel**.

**Justificación**:
- SQLModel (y SQLAlchemy) **NO** soporta M2M con atributos usando el atajo `sa_relationship_kwargs={'secondary': tabla}`
- Una tabla intermedia explícita permite definir campos extra (como `es_removible`) como parte del modelo
- Se definen `Relationship` en ambos lados apuntando a la tabla intermedia

**Ejemplo para `ProductoIngrediente`**:
```python
# En productos/model.py o archivo compartido
class ProductoIngrediente(SQLModel, table=True):
    __tablename__ = "producto_ingrediente"
    producto_id: int = Field(foreign_key="producto.id", primary_key=True)
    ingrediente_id: int = Field(foreign_key="ingrediente.id", primary_key=True)
    es_removible: bool = Field(default=True)
    
    # Relationships
    producto: "Producto" = Relationship(back_populates="ingredientes_links")
    ingrediente: "Ingrediente" = Relationship(back_populates="productos_links")

# En productos/model.py
class Producto(SQLModel, table=True):
    # ... otros campos ...
    ingredientes_links: list[ProductoIngrediente] = Relationship(back_populates="producto")
    
    # Helper property para obtener ingredientes fácil
    @property
    def ingredientes(self) -> list["Ingrediente"]:
        return [link.ingrediente for link in self.ingredientes_links]

# En ingredientes/model.py
class Ingrediente(SQLModel, table=True):
    # ... otros campos ...
    productos_links: list[ProductoIngrediente] = Relationship(back_populates="ingrediente")
```

**Para M2M simple** (ej. `UsuarioRol` sin atributos): También lo haremos explícito para mantener la consistencia, aunque SQLModel lo soporte con `secondary`.

## Risks / Trade-offs

### Risk 1: Migraciones Alembic con SQLModel Async
**Riesgo**: La integración de Alembic con SQLModel async requiere configuración especial en `env.py` (asyncio, NullPool, run_sync). Puede tener fricciones iniciales.

**Mitigación**:
- Seguir la configuración documentada: `async_engine_from_config`, `pool.NullPool`, `await connection.run_sync()`
- Verificar siempre las migraciones generadas antes de aplicarlas
- En caso de problemas, escribir migraciones manuales en lugar de confiar en autogenerate

### Risk 2: Conexión a PostgreSQL en desarrollo
**Riesgo**: Los desarrolladores pueden no tener PostgreSQL instalado o configurado localmente.

**Mitigación**:
- Documentar claramente los pasos de setup en README.md
- Proporcionar un `docker-compose.yml` opcional para levantar PostgreSQL rápido
- Usar `python-dotenv` para cargar variables de entorno desde `.env` (que no se commitea)

### Risk 3: JWT Secret Key comprometida
**Riesgo**: Si la SECRET_KEY se expone, un atacante puede falsificar tokens JWT.

**Mitigación**:
- Generar SECRET_KEY aleatoria fuerte (mínimo 32 bytes) en producción
- Nunca commitear `.env` con secrets reales
- Rotar claves periódicamente (invalida todos los tokens actuales, pero es necesario)
- Usar HTTPS en producción para evitar interceptación

### Risk 4: Seed data idempotencia
**Riesgo**: Ejecutar el script de seed data múltiples veces podría duplicar registros.

**Mitigación**:
- Verificar existencia antes de insertar (ej. `session.exec(select(Rol).where(Rol.nombre == 'ADMIN')).first()`)
- El script debe ser idempotente: ejecutable múltiples veces sin efectos secundarios
- Usar transacciones: si algo falla, hacer rollback

### Risk 5: Rate Limiting en desarrollo con múltiples desarrolladores
**Riesgo**: Si comparten IP (ej. VPN de oficina), el rate limiting podría bloquear a todos.

**Mitigación**:
- Deshabilitar rate limiting en entorno de desarrollo (`ENVIRONMENT=development`)
- O hacer que el rate limiter use una clave distinta (ej. API key o user ID) en dev

### Trade-off: SQLModel vs SQLAlchemy puro
**Decisión**: SQLModel
**Trade-off**: SQLModel es más nuevo y tiene menos documentación/comunidad que SQLAlchemy puro. Sin embargo, la integración con FastAPI/Pydantic justifica el riesgo.

### Trade-off: Rate Limiting en la app vs en el proxy
**Decisión**: En la app (slowapi)
**Trade-off**: El rate limiting en la app consume recursos del servidor. En producción, idealmente debe estar en el reverse proxy (nginx/Cloudflare). Pero para desarrollo y control granular, lo hacemos en la app.

### Trade-off: M2M con tablas explícitas vs atajo secondary
**Decisión**: Tablas explícitas
**Trade-off**: Requiere más código (definir la tabla intermedia como modelo), pero es la única forma de soportar atributos en la relación. Para M2M simples también lo usamos por consistencia.

## Migration Plan (Despliegue)

1. **Instalar dependencias**: `pip install -r backend/requirements.txt` (incluye fastapi, sqlmodel, alembic, asyncpg, python-jose, passlib[bcrypt], python-dotenv, slowapi)
2. **Configurar variables de entorno**: Copiar `.env.example` a `.env` y configurar DATABASE_URL (con `+asyncpg`), SECRET_KEY, etc.
3. **Crear base de datos**: `createdb foodstore` (o usar el comando de PostgreSQL)
4. **Configurar Alembic**: Editar `alembic/env.py` para soporte async (ver sección Decisions #2)
5. **Ejecutar migraciones**: `alembic upgrade head` (crea todas las tablas)
6. **Cargar seed data**: `python -m app.core.seed` (inserta roles, estados, admin)
7. **Levantar servidor**: `uvicorn app.main:app --reload` (FastAPI en puerto 8000, async)
8. **Verificar**: Visitar `http://localhost:8000/docs` para ver Swagger UI

**Rollback**:
- Si algo falla, ejecutar `alembic downgrade -1` para revertir la última migración
- O `alembic downgrade base` para revertir todas las migraciones
- Eliminar la base de datos y volver a crearla si es necesario
