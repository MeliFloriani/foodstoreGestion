## 1. Setup and Dependencies

- [x] 1.1 Install backend dependencies: fastapi, uvicorn[standard], sqlmodel, alembic, psycopg2-binary, python-jose[cryptography], passlib[bcrypt], python-dotenv, slowapi
- [x] 1.2 Create `backend/requirements.txt` with all dependencies pinned (or use poetry/pip-tools)
- [x] 1.3 Create `backend/.env.example` with template variables: DATABASE_URL, SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS, ENVIRONMENT
- [x] 1.4 Initialize Alembic: `cd backend && alembic init alembic` (configure `alembic.ini` and `alembic/env.py` for SQLModel)

## 2. Core Module Implementation

- [x] 2.1 Create `backend/app/core/__init__.py` exporting key functions
- [x] 2.2 Implement `backend/app/core/config.py`: Pydantic BaseSettings with fields: DATABASE_URL, SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES (default 30), REFRESH_TOKEN_EXPIRE_DAYS (default 7), ENVIRONMENT (default "development")
- [x] 2.3 Implement `backend/app/core/database.py`: SQLModel engine creation (from config.DATABASE_URL), session factory (sessionmaker), `get_session()` dependency for FastAPI
- [x] 2.4 Implement `backend/app/core/security.py`: `hash_password(password)` using passlib with bcrypt (cost >= 12), `verify_password(plain, hashed)`, `create_access_token(data, expires_delta)` using python-jose JWT (HS256), `decode_access_token(token)` with error handling

## 3. Database Schema (SQLModel + Alembic)

- [x] 3.1 Define SQLModel classes in each module's `model.py` for all 16 entities (Usuario, Rol, UsuarioRol, RefreshToken, DireccionEntrega, Categoria, Producto, Ingrediente, ProductoCategoria, ProductoIngrediente, FormaPago, EstadoPedido, Pedido, DetallePedido, HistorialEstadoPedido, Pago)
- [x] 3.2 Ensure all models inherit from `SQLModel, table=True` and include proper `Field()` definitions with primary keys, foreign keys, and nullable flags
- [x] 3.3 Define relationships in SQLModel: Usuario.refresh_tokens, Usuario.roles, Pedido.detalles, Producto.ingredientes (with `sa_relationship_kwargs`)
- [x] 3.4 Add `eliminado_en: Optional[datetime] = Field(default=None)` to entities requiring soft delete (Usuario, DireccionEntrega, Categoria, Producto, Ingrediente)
- [x] 3.5 Configure Alembic `env.py` to import all SQLModel classes and use `target_metadata = SQLModel.metadata`
- [ ] 3.6 Generate initial migration: `cd backend && alembic revision --autogenerate -m "Initial schema with all 16 tables"` ~ Requires PostgreSQL running
- [ ] 3.7 Review the generated migration file, ensure all tables and relationships are correctly created ~ Requires 3.6
- [ ] 3.8 Apply migration: `cd backend && alembic upgrade head` ~ Requires PostgreSQL + 3.7

## 4. FastAPI App Configuration

- [x] 4.1 Create/update `backend/app/main.py`: FastAPI app instantiation with title "Food Store API", version, description
- [x] 4.2 Add CORS middleware: `app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])`
- [x] 4.3 Add rate limiting middleware using `slowapi`: `limiter = Limiter(key_func=get_remote_address)` and `app.state.limiter = limiter`
- [x] 4.4 Register all module routers under `/api/v1` prefix: include routers from auth, usuarios, productos, categorias, ingredientes, pedidos, pagos, direcciones, admin, refreshtokens
- [x] 4.5 Configure Swagger UI and ReDoc: ensure `docs_url="/docs"`, `redoc_url="/redoc"` (default FastAPI behavior)
- [x] 4.6 Add startup event to verify database connection: `@app.on_event("startup")` with `engine.connect()` test

## 5. Error Handling (RFC 7807)

- [x] 5.1 Create `backend/app/core/errors.py` with custom exception classes: `BusinessError`, `NotFoundError`, `InsufficientStockError` (inherit from Exception)
- [x] 5.2 Implement RFC 7807 response helper: `create_problem_response(status_code, type, title, detail, instance)` returning JSON with `Content-Type: application/problem+json`
- [x] 5.3 Add global exception handler for `HTTPException`: catches FastAPI's HTTPException, returns RFC 7807 format with `status`, `type`, `title`, `detail`, `instance` (request.url.path)
- [x] 5.4 Add global exception handler for `RequestValidationError`: catches Pydantic validation errors, returns RFC 7807 with `status: 422`, `detail` containing validation errors array
- [x] 5.5 Add global exception handler for uncaught exceptions: catches generic Exception, returns RFC 7807 with `status: 500`, logs the error server-side (in production, don't expose details)
- [x] 5.6 Add rate limit exceeded handler: catches `RateLimitExceeded` from slowapi, returns RFC 7807 with `status: 429`, `type: /errors/rate-limit`, includes `Retry-After` header

## 6. Seed Data Script

- [x] 6.1 Create `backend/app/core/seed.py` with `seed_data()` function that:
  - Checks if data exists before inserting (idempotent)
  - Inserts 4 roles: ADMIN (1), STOCK (2), PEDIDOS (3), CLIENT (4)
  - Inserts 6 order states: PENDIENTE, CONFIRMADO, EN_PREPARACION, EN_CAMINO, ENTREGADO, CANCELADO
  - Inserts payment methods: EFECTIVO, TARJETA, MERCADOPAGO, TRANSFERENCIA
  - Inserts admin user (email: admin@foodstore.com, password: hashed securely, assign ADMIN role)
- [x] 6.2 Ensure seed script uses database session from `database.get_session()` and wraps inserts in a transaction
- [x] 6.3 Make seed script runnable as module: `if __name__ == "__main__": seed_data()`
- [ ] 6.4 Test seed script: `cd backend && python -m app.core.seed` ~ Requires PostgreSQL + migrations applied (3.8)

## 7. Integration and Verification

- [ ] 7.1 Test FastAPI app startup: `cd backend && uvicorn app.main:app --reload` ~ Requires PostgreSQL + migrations
- [ ] 7.2 Verify Swagger docs at `http://localhost:8000/docs`: all module routers visible ~ Requires 7.1
- [ ] 7.3 Test CORS: make request from `localhost:5173` to `localhost:8000/api/v1/...`, verify CORS headers ~ Requires 7.1
- [ ] 7.4 Test rate limiting: make 6 rapid requests to login endpoint, verify 429 response with RFC 7807 format ~ Requires 7.1, login endpoint must exist
- [ ] 7.5 Test error handling: make request to non-existent endpoint, verify 404 RFC 7807 response ~ Requires 7.1
- [ ] 7.6 Test database connection: verify all 16 tables exist in PostgreSQL after migration ~ Requires 3.8
- [ ] 7.7 Test seed data: verify roles, states, payment methods, and admin user inserted correctly ~ Requires 6.4
- [ ] 7.8 Test JWT creation/verification: use `security.py` functions to create and decode a token ~ Can run in Python shell
- [ ] 7.9 Test password hashing: use `security.py` to hash and verify a password ~ Can run in Python shell
