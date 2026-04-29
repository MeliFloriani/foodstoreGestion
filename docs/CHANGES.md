# Changes — Mapa Completo de Food Store

> Este documento define el mapa completo de changes para desarrollar Food Store de principio a fin.
> Cada change agrupa funcionalidad relacionada y las historias de usuario que implementa.
> El orden de implementación respeta las dependencias técnicas y de negocio.

---

## Change 01: project-setup

**Stack**: Git, proyecto vacío

**Funcionalidad**: Scaffolding inicial del monorepo y estructura base del proyecto.

**Historias de usuario**:
- US-000: Inicialización del repositorio y estructura del proyecto

**Criterios de aceptación**:
- [ ] Backend con estructura feature-first: carpetas por módulo (`auth/`, `usuarios/`, `productos/`, `categorias/`, `ingredientes/`, `pedidos/`, `pagos/`, `direcciones/`, `admin/`, `refreshtokens/`)
- [ ] Frontend con estructura FSD: `app/`, `pages/`, `widgets/`, `features/`, `entities/`, `shared/`
- [ ] `.gitignore` que excluye `.env`, `__pycache__/`, `node_modules/`, `.venv/`, `*.pyc`, `dist/`, `.DS_Store`
- [ ] README.md raíz con instrucciones básicas de setup

**Dependencias**: Ninguna — es el punto de partida.

---

## Change 02: backend-core

**Stack**: FastAPI, SQLModel, Alembic, PostgreSQL

**Funcionalidad**: Configuración del backend con FastAPI, PostgreSQL, migraciones Alembic, seed data, manejo de errores y validación de inputs.

**Historias de usuario**:
- US-000a: Configuración del entorno backend (FastAPI + dependencias)
- US-000b: Configuración de PostgreSQL, migraciones y seed data
- US-068: Manejo de errores estandarizado en backend
- US-074: Validación y sanitización de inputs

**Criterios de aceptación**:
- [ ] FastAPI configurado con: CORS middleware, rate limiting middleware, routers registrados con prefijo `/api/v1`
- [ ] Documentación Swagger accesible en `/docs` y ReDoc en `/redoc`
- [ ] Módulo `core/` con: `config.py` (lectura de variables de entorno), `database.py` (engine y session factory), `security.py` (funciones de hashing y JWT)
- [ ] Todas las tablas del ERD v5 creadas via Alembic: Usuario, Rol, UsuarioRol, RefreshToken, DireccionEntrega, Categoria, Producto, Ingrediente, ProductoCategoria, ProductoIngrediente, FormaPago, EstadoPedido, Pedido, DetallePedido, HistorialEstadoPedido, Pago
- [ ] Seed data cargado: 4 Roles (ADMIN, STOCK, PEDIDOS, CLIENT), 6 EstadoPedido, Formas de pago, usuario administrador
- [ ] Errores siguen formato RFC 7807: `{ type, title, status, detail, instance }`
- [ ] Rate limiting en login: máximo 5 intentos por IP en 15 minutos

**Dependencias**:
- Change 01 (`project-setup`) — infraestructura base

---

## Change 03: backend-patterns

**Stack**: Python, SQLAlchemy, FastAPI

**Funcionalidad**: Implementación de los patrones de infraestructura del backend: BaseRepository genérico, Unit of Work, y dependencias de FastAPI.

**Historias de usuario**:
- US-000d: Implementación de patrones base (BaseRepository, Unit of Work, dependencias FastAPI)

**Criterios de aceptación**:
- [ ] `BaseRepository[T]` genérico con métodos: `get_by_id(id)`, `list_all(skip, limit, filters)`, `count(filters)`, `create(obj)`, `update(id, data)`, `soft_delete(id)`, `hard_delete(id)`
- [ ] `get_by_id` y `list_all` excluyen registros con `eliminado_en IS NOT NULL` por defecto (soft delete)
- [ ] `UnitOfWork` implementado como context manager (`async with`) que: crea sesión, expone repositorios, ejecuta `commit()` al salir o `rollback()` si hay excepción
- [ ] Dependencia `get_current_user` que extrae token, decodifica JWT, retorna usuario o lanza HTTP 401
- [ ] Dependencia factory `require_role(roles)` que verifica roles y lanza HTTP 403 si no tiene permiso
- [ ] Ningún service hace `session.commit()` directamente — el UoW lo maneja

**Dependencias**:
- Change 02 (`backend-core`) ��� tables y seed cargados

---

## Change 04: frontend-core

**Stack**: React, TypeScript, Vite, Zustand, TanStack Query, Axios

**Funcionalidad**: Configuración inicial del frontend con React, Vite, todos los stores de Zustand, TanStack Query, Axios con interceptores, routing y manejo de errores.

**Historias de usuario**:
- US-000c: Configuración del entorno frontend (React + Vite + dependencias)
- US-000e: Configuración de los stores de Zustand (authStore, cartStore, paymentStore, uiStore)
- US-066: Manejo de token expirado en frontend
- US-067: Manejo de errores global en frontend

**Criterios de aceptación**:
- [ ] React + TypeScript + Vite arrancando en puerto 5173
- [ ] Tailwind CSS configurado con purging en producción
- [ ] 4 Zustand stores implementados con persistencia:
  - `authStore`: accessToken, refreshToken, user, isAuthenticated — persiste en localStorage
  - `cartStore`: items con producto, cantidad, personalización — persiste en localStorage
  - `paymentStore`: checkoutStep, preferenceId, paymentStatus — SIN persistencia
  - `uiStore`: theme, sidebarOpen, toasts — persiste solo theme
- [ ] Axios configurado con interceptor de request que adjunta Bearer token
- [ ] Axios interceptor de response que detecta 401, hace refresh automático, y reintenta request original
- [ ] TanStack Query configurado con `QueryClientProvider` y defaults razonables
- [ ] Routing base con react-router-dom (rutas públicas y privadas)
- [ ] Manejo de errores global: toasts por código HTTP (400, 403, 404, 429, 500)

**Dependencias**:
- Change 01 (`project-setup`) — estructura del proyecto

---

## Change 05: authentication

**Stack**: FastAPI, JWT, bcrypt

**Funcionalidad**: Módulo completo de autenticación: registro, login, refresh, logout con rotación de tokens.

**Historias de usuario**:
- US-001: Registro de cliente
- US-002: Login de usuario
- US-003: Refresh de token
- US-004: Logout
- US-073: Rate limiting en endpoints sensibles

**Criterios de aceptación**:
- [ ] `POST /api/v1/auth/register`: registra con nombre, email, password — asigna automáticamente rol CLIENT
- [ ] `POST /api/v1/auth/login`: retorna access token (30 min) + refresh token (7 días) — rate limited 5/15min
- [ ] `POST /api/v1/auth/refresh`: rota refresh token, genera nuevo par
- [ ] `POST /api/v1/auth/logout`: invalida refresh token en BD
- [ ] Contraseña hasheada con bcrypt (cost factor >= 10)
- [ ] Refresh token con rotación: al usar uno, el anterior se revoca y se emite nuevo
- [ ] Detección de replay attack: si se reusa refresh token, se invalidan TODOS los tokens del usuario

**Endpoints**:
```
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
POST   /api/v1/auth/logout
GET    /api/v1/auth/me
```

**Dependencias**:
- Change 02 (`backend-core`) — schemas Pydantic, seguridad
- Change 03 (`backend-patterns`) — dependencies

---

## Change 06: authorization

**Stack**: FastAPI

**Funcionalidad**: Sistema completo de autorización basado en roles (RBAC) y protección de rutas.

**Historias de usuario**:
- US-005: Gestión de roles (RBAC)
- US-006: Protección de rutas por rol

**Criterios de aceptación**:
- [ ] 4 roles: ADMIN (1), STOCK (2), PEDIDOS (3), CLIENT (4)
- [ ] Un usuario puede tener múltiples roles simultáneamente (M2M con restricción UNIQUE compuesta)
- [ ] Solo ADMIN puede asignar/modificar roles de otros usuarios
- [ ] `PUT /api/v1/usuarios/{id}/roles`: asignar roles — requiere ADMIN
- [ ] ENDPOINT sin token válido retorna HTTP 401
- [ ] ENDPOINT con rol insuficiente retorna HTTP 403
- [ ] Rutas públicas (catálogo, login, registro) no requieren auth

**Endpoints**:
```
PUT    /api/v1/usuarios/{id}/roles
```

**Dependencias**:
- Change 05 (`authentication`) — usuario autenticado

---

## Change 07: navigation-ui

**Stack**: React, Zustand

**Funcionalidad**: Navegación adaptada al rol del usuario y protección de rutas en frontend.

**Historias de usuario**:
- US-075: Navegación por rol
- US-076: Protección de rutas en frontend

**Criterios de aceptación**:
- [ ] Menú para CLIENT: Catálogo, Mi Carrito, Mis Pedidos, Mi Perfil, Mis Direcciones
- [ ] Menú para STOCK: Productos, Categorías, Ingredientes, Stock
- [ ] Menú para PEDIDOS: Panel de Pedidos
- [ ] Menú para ADMIN: todas las opciones + Usuarios + Métricas + Configuración
- [ ] Usuario no autenticado ve: Catálogo, Login, Registrarse
- [ ] Guards de rutas: no autenticado → redirigido al login
- [ ] Guard con rol insuficiente → pantalla 403 o redirigido

**Dependencias**:
- Change 04 (`frontend-core`) — stores Zustand
- Change 05 (`authentication`) — usuario y roles

---

## Change 08: categories

**Stack**: FastAPI, PostgreSQL CTE

**Funcionalidad**: CRUD completo de categorías con soporte jerárquico (CTE recursiva).

**Historias de usuario**:
- US-007: Crear categoría
- US-008: Listar categorías jerárquicas
- US-009: Editar categoría
- US-010: Eliminar categoría (soft delete)

**Criterios de aceptación**:
- [ ] `POST /api/v1/categorias`: crea categoría — optionally as child de otra
- [ ] `GET /api/v1/categorias`: retorna árbol anidado (CTE recursiva)
- [ ] `PUT /api/v1/categorias/:id`: actualiza nombre o parentId
- [ ] `DELETE /api/v1/categorias/:id`: soft delete — valida que no tenga productos activos
- [ ] No permite ciclos (A padre de B, B padre de A)
- [ ] No puede asignar como padre de sí misma
- [ ] Requiere rol STOCK o ADMIN

**Endpoints**:
```
GET    /api/v1/categorias
POST   /api/v1/categorias
PUT    /api/v1/categorias/:id
DELETE /api/v1/categorias/:id
```

**Dependencias**:
- Change 03 (`backend-patterns`) — repository y UoW
- Change 06 (`authorization`) — protección de rutas

---

## Change 09: ingredients

**Stack**: FastAPI

**Funcionalidad**: CRUD de ingredientes con flag de alérgenos.

**Historias de usuario**:
- US-011: Crear ingrediente
- US-012: Listar ingredientes
- US-013: Editar ingrediente
- US-014: Eliminar ingrediente (soft delete)

**Criterios de aceptación**:
- [ ] `POST /api/v1/ingredientes`: crea con nombre y flag `es_alergeno`
- [ ] `GET /api/v1/ingredientes`: lista todos — filtro opcional por `es_alergeno`
- [ ] `PUT /api/v1/ingredientes/:id`: actualiza nombre o flag
- [ ] `DELETE /api/v1/ingredientes/:id`: soft delete
- [ ] Nombre único — requiere rol STOCK o ADMIN

**Endpoints**:
```
GET    /api/v1/ingredientes
POST   /api/v1/ingredientes
PUT    /api/v1/ingredientes/:id
DELETE /api/v1/ingredientes/:id
```

**Dependencias**:
- Change 03 (`backend-patterns`) — repository y UoW
- Change 06 (`authorization`) — protección de rutas

---

## Change 10: products

**Stack**: FastAPI, PostgreSQL

**Funcionalidad**: CRUD completo del catálogo de productos con categorías, ingredientes, stock y filtrado por alérgenos.

**Historias de usuario**:
- US-015: Crear producto
- US-016: Asociar producto a categorías
- US-017: Asociar ingredientes a producto
- US-018: Listar productos del catálogo (público)
- US-019: Ver detalle de producto
- US-020: Editar producto
- US-021: Gestionar stock de producto
- US-022: Eliminar producto (soft delete)
- US-023: Filtrar productos por alérgenos

**Criterios de aceptación**:
- [ ] `POST /api/v1/productos`: crea producto con precio (NUMERIC), stock (INTEGER), imagen, disponibilidad
- [ ] `PUT /api/v1/productos/:id/categorias`: asocia a múltiples categorías (M2M)
- [ ] `PUT /api/v1/productos/:id/ingredientes`: associa ingredientes con flag es_removible
- [ ] `GET /api/v1/productos`: lista — filtros por categoría, nombre, precio, disponibilidad — público
- [ ] `GET /api/v1/productos/:id`: detalle con categorías, ingredientes (alérgenos destacados), stock
- [ ] `PUT /api/v1/productos/:id`: actualiza campos
- [ ] `PATCH /api/v1/productos/:id/stock`: actualiza cantidad — atomic con WHERE
- [ ] `DELETE /api/v1/productos/:id`: soft delete
- [ ] `GET /api/v1/productos?excluirAlergenos=1,3`: filtra productos que NO contienen esos ingredientes
- [ ] Catálogo público solo muestra productos con `disponible=true` y `eliminado_en IS NULL`
- [ ] Requiere rol STOCK o ADMIN para operaciones write

**Endpoints**:
```
GET    /api/v1/productos
GET    /api/v1/productos/:id
POST   /api/v1/productos
PUT    /api/v1/productos/:id
PATCH  /api/v1/productos/:id/stock
DELETE /api/v1/productos/:id
PUT    /api/v1/productos/:id/categorias
PUT    /api/v1/productos/:id/ingredientes
```

**Dependencias**:
- Change 08 (`categories`) — categorías existentes
- Change 09 (`ingredients`) — ingredientes existentes
- Change 03 (`backend-patterns`) — repository y UoW
- Change 06 (`authorization`) — protección de rutas

---

## Change 11: customer-profile

**Stack**: FastAPI

**Funcionalidad**: Gestión del perfil del cliente y sus direcciones de entrega.

**Historias de usuario**:
- US-061: Ver perfil propio
- US-062: Editar perfil propio
- US-024: Crear dirección de entrega
- US-025: Listar direcciones
- US-026: Editar dirección
- US-027: Eliminar dirección
- US-028: Establecer dirección predeterminada

**Criterios de aceptación**:
- [ ] `GET /api/v1/perfil`: muestra datos propios — extrae userId del JWT
- [ ] `PUT /api/v1/perfil`: actualiza nombre, teléfono
- [ ] `POST /api/v1/direcciones`: crea dirección — primera es predeterminada automáticamente
- [ ] `GET /api/v1/direcciones`: lista propias
- [ ] `PUT /api/v1/direcciones/:id`: edita dirección
- [ ] `DELETE /api/v1/direcciones/:id`: elimina (si es principal, otra se vuelve principal)
- [ ] `PATCH /api/v1/direcciones/:id/principal`: establece como predeterminada — solo una por usuario
- [ ] Cliente solo ve y opera sobre sus propias direcciones (ownership por userId del JWT)

**Endpoints**:
```
GET    /api/v1/perfil
PUT    /api/v1/perfil
GET    /api/v1/direcciones
POST   /api/v1/direcciones
PUT    /api/v1/direcciones/:id
DELETE /api/v1/direcciones/:id
PATCH  /api/v1/direcciones/:id/principal
```

**Dependencias**:
- Change 05 (`authentication`) — usuario autenticado
- Change 06 (`authorization`) — ownership

---

## Change 12: shopping-cart

**Stack**: React, Zustand

**Funcionalidad**: Carrito de compras completamente client-side con persistencia.

**Historias de usuario**:
- US-029: Agregar producto al carrito
- US-030: Personalizar producto (excluir ingredientes)
- US-031: Eliminar producto del carrito
- US-032: Vaciar carrito
- US-033: Ver carrito
- US-034: Ver total del carrito

**Criterios de aceptación**:
- [ ] Agregar al carrito: si ya existe, incrementa cantidad — no duplica
- [ ] Personalización: solo permite excluir ingredientes que el producto tiene
- [ ] Persistencia: sobrevive a cierre de navegador, refresh, logout/login
- [ ] Cálculo de totales: suma de (cantidad × precio)
- [ ] Remover: elimina ítem específico
- [ ] Vaciar: limpia todos los ítems
- [ ] Client-side only: NO existe endpoint para carrito en backend

**Dependencias**:
- Change 04 (`frontend-core`) — cartStore
- Change 10 (`products`) — para agregar ítems del catálogo

---

## Change 13: orders

**Stack**: FastAPI, PostgreSQL, MercadoPago

**Funcionalidad**: Gestión completa del ciclo de vida de pedidos: creación (UoW), listados, detalle, máquina de estados (FSM), historial append-only, cancelación.

**Historias de usuario**:
- US-035: Crear pedido
- US-037: Ver mis pedidos
- US-038: Ver detalle del pedido
- US-039: Avanzar estado del pedido
- US-040: Ver historial de estados
- US-041: Cancelar pedido (con restauración de stock)
- US-042: Ver transitions posibles

**Criterios de aceptación**:
- [ ] `POST /api/v1/pedidos`: crea pedido ATÓMICO dentro de UoW
  - Valida stock suficiente (SELECT FOR UPDATE)
  - Genera snapshots de precios, nombres, dirección
  - Crea Pedido, DetallePedido (con personalización INTEGER[]), HistorialEstadoPedido
  - Todo o nada — rollback si falla
- [ ] `GET /api/v1/pedidos`: lista — CLIENT ve propios, ADMIN/PEDIDOS ven todos
- [ ] `GET /api/v1/pedidos/:id`: detalle completo con items, historial, pagos
- [ ] `PATCH /api/v1/pedidos/:id/avanzar`: avanza al siguiente estado — valida transición
- [ ] `PATCH /api/v1/pedidos/:id/cancelar`: cancela — si ya confirmado, restaura stock
- [ ] `GET /api/v1/pedidos/:id/historial`: timeline append-only
- [ ] FSM implementada:
  - PENDIENTE → CONFIRMADO (solo automático por pago aprobado)
  - CONFIRMADO → EN_PREPARACIÓN → EN_CAMINO → ENTREGADO (manual)
  - PENDIENTE/CONFIRMADO → CANCELADO
  - EN_PREPARACIÓN → CANCELADO (solo ADMIN)
- [ ] Solo ADMIN puede cancelar desde EN_PREPARACIÓN

**Endpoints**:
```
GET    /api/v1/pedidos
GET    /api/v1/pedidos/:id
POST   /api/v1/pedidos
PATCH  /api/v1/pedidos/:id/avanzar
PATCH  /api/v1/pedidos/:id/cancelar
GET    /api/v1/pedidos/:id/historial
```

**Dependencias**:
- Change 10 (`products`) — productos y stock
- Change 11 (`customer-profile`) — direcciones de entrega
- Change 03 (`backend-patterns`) — UoW para atomicidad
- Change 06 (`authorization`) — protección de rutas

---

## Change 14: payments

**Stack**: FastAPI, MercadoPago SDK

**Funcionalidad**: Integración completa con MercadoPago: tokenización, webhook/IPN, pagos idempotentes.

**Historias de usuario**:
- US-045: Pagar con MercadoPago
- US-046: Confirmación automática de pago (webhook)
- US-047: Reintentar pago
- US-048: Ver historial de pagos

**Criterios de aceptación**:
- [ ] `POST /api/v1/pagos/crear-preferencia`: crea preferencia MP — retorna init_point
- [ ] Frontend redirige a MP para completar pago
- [ ] `POST /api/v1/pagos/webhook`: endpoint IPN
  - Verifica estado consultando API de MP (nunca confía solo en webhook)
  - Si `approved`: transiciona pedido PENDIENTE → CONFIRMADO + decrementa stock
  - idempotency_key evita cobros duplicados
- [ ] Cliente puede reintentar si rechazado
- [ ] `GET /api/v1/pagos/pedido/:pedido_id`: historial de pagos
- [ ] Datos de tarjeta tokenizados en browser via SDK — nunca tocan servidor (PCI SAQ-A)

**Endpoints**:
```
POST   /api/v1/pagos/crear-preferencia
POST   /api/v1/pagos/webhook
GET    /api/v1/pagos/pedido/:pedido_id
```

**Dependencias**:
- Change 13 (`orders`) — pedidos en estado PENDIENTE

---

## Change 15: admin-dashboard

**Stack**: React, Recharts

**Funcionalidad**: Panel de administración con métricas, gráficos, gestión de usuarios y pedidos.

**Historias de usuario**:
- US-051: Dashboard con métricas
- US-052: Gestión de usuarios
- US-053: Métricas del sistema
- US-054: Asignar roles a usuarios

**Criterios de aceptación**:
- [ ] Dashboard KPIs: pedidos hoy, ingresos hoy, pedidos pendientes, productos low-stock
- [ ] Gráficos: pedidos por día (línea), ventas por categoría (pie), ingresos por día (bar)
- [ ] CRUD usuarios: listar, crear, editar, desactivar
- [ ] Gestión de pedidos: ve todos, puede avanzar estados, puede cancelar (excepto EN_PREPARACIÓN sin ser ADMIN)
- [ ] Gestión de stock: tabla de productos con stock bajo阈值
- [ ] Solo ADMIN tiene acceso

**Dependencias**:
- Change 10 (`products`) — gestión de productos
- Change 13 (`orders`) — gestión de pedidos
- Change 06 (`authorization`) — protección ADMIN

---

## Resumen de Dependencias

| Change | Depende de | Por qué |
|--------|-----------|--------|
| 02-backend-core | 01-project-setup | Infraestructura base |
| 03-backend-patterns | 02-backend-core | Tablas y seed creados |
| 04-frontend-core | 01-project-setup | Estructura base |
| 05-authentication | 02, 03 | Usuario, JWT, roles |
| 06-authorization | 05-authentication | Usuario deve estar logueado |
| 07-navigation-ui | 04, 05 | Stores y usuario |
| 08-categories | 03, 06 | Repository, protección |
| 09-ingredients | 03, 06 | Repository, protección |
| 10-products | 08, 09, 03, 06 | Dependencias FK (categorías, ingredientes) |
| 11-customer-profile | 05-authentication, 06 | Usuario logueado, ownership |
| 12-shopping-cart | 04, 10 | Stores, productos |
| 13-orders | 10, 11, 03, 06 | Productos, direcciones, UoW, roles |
| 14-payments | 13 | Pedidos en PENDIENTE |
| 15-admin-dashboard | 10, 13, 06 | Productos, pedidos, roles |

---

## Orden de Implementación Sugerido

```
Grupo 1: Foundation (sin deps)
  └─ 01-project-setup → 02-backend-core → 03-backend-patterns → 04-frontend-core

Grupo 2: Identity (deps: foundation)
  └─ 05-authentication → 06-authorization → 07-navigation-ui

Grupo 3: Catalog (deps: identity)
  └─ 08-categories → 09-ingredients → 10-products

Grupo 4: Customer (deps: auth)
  └─ 11-customer-profile → 12-shopping-cart

Grupo 5: Core Business (deps: catalog, customer)
  └─ 13-orders → 14-payments

Grupo 6: Admin (deps: business)
  └─ 15-admin-dashboard
```

---

## Convenciones

- **Nombre de change**: kebab-case (`authentication`, no `auth-module`)
- **Un change = un equipo de trabajo**: funcionalidad coherente, no granularidad de tarea
- **Arte por change**: `proposal.md` + `design.md` + `tasks.md`
- **Inicio rápido**: Los primeros changes (01-04) son setup puro, pueden combinarse si el equipo lo decide
- **Validación**: Cada change se verifica contra sus criterios de aceptación antes dearchivar

---

*Documento generado automáticamente. Actualizar solo con consentimiento del equipo.*