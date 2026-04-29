## ADDED Requirements

### Requirement: FastAPI app configuration with middleware and docs
The system SHALL configure a FastAPI application with CORS middleware, rate limiting middleware, and registered routers under `/api/v1` prefix. The system SHALL provide Swagger documentation at `/docs` and ReDoc at `/redoc`.

#### Scenario: FastAPI app starts with correct configuration
- **WHEN** the FastAPI application starts
- **THEN** CORS middleware is configured to allow requests from `http://localhost:5173` (frontend dev server)
- **THEN** rate limiting middleware is applied
- **THEN** all module routers (auth, usuarios, productos, categorias, ingredientes, pedidos, pagos, direcciones, admin, refreshtokens) are registered with prefix `/api/v1`
- **THEN** Swagger UI is accessible at `http://localhost:8000/docs`
- **THEN** ReDoc is accessible at `http://localhost:8000/redoc`

### Requirement: CORS middleware configuration
The system SHALL configure CORS to allow credentials, specific methods (GET, POST, PUT, PATCH, DELETE, OPTIONS), and specific headers (Content-Type, Authorization).

#### Scenario: CORS allows frontend requests
- **WHEN** a request originates from `http://localhost:5173`
- **THEN** the response includes `Access-Control-Allow-Origin: http://localhost:5173`
- **THEN** the response includes `Access-Control-Allow-Credentials: true`

#### Scenario: CORS rejects unauthorized origins
- **WHEN** a request originates from an origin not in the allowed list (e.g., `http://evil.com`)
- **THEN** the response does NOT include `Access-Control-Allow-Origin` header

### Requirement: Rate limiting on login endpoint
The system SHALL limit login attempts to 5 per IP address within 15 minutes. Exceeding this limit SHALL return HTTP 429 with RFC 7807 format.

#### Scenario: Successful login within rate limit
- **WHEN** an IP address makes 4 login requests in 15 minutes
- **THEN** all requests are processed normally (HTTP 200 or 401 depending on credentials)

#### Scenario: Rate limit exceeded on login
- **WHEN** an IP address makes 6 login requests in 15 minutes
- **THEN** the 6th request returns HTTP 429 (Too Many Requests)
- **THEN** the response follows RFC 7807 format with `type: /errors/rate-limit`
- **THEN** the response includes `Retry-After` header indicating when to retry

### Requirement: API router registration
The system SHALL register all module routers under the `/api/v1` prefix automatically on startup.

#### Scenario: Routers registered on startup
- **WHEN** the FastAPI application starts
- **THEN** the following routers are accessible:
  - `/api/v1/auth/*`
  - `/api/v1/usuarios/*`
  - `/api/v1/productos/*`
  - `/api/v1/categorias/*`
  - `/api/v1/ingredientes/*`
  - `/api/v1/pedidos/*`
  - `/api/v1/pagos/*`
  - `/api/v1/direcciones/*`
  - `/api/v1/admin/*`
  - `/api/v1/refreshtokens/*`

#### Scenario: Router 404 for unregistered paths
- **WHEN** a request is made to `/api/v1/nonexistent`
- **THEN** the system returns HTTP 404
