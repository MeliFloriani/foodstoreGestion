## ADDED Requirements

### Requirement: RFC 7807 error format for HTTP exceptions
The system SHALL return all HTTP errors in RFC 7807 format: `{ type, title, status, detail, instance }`.

#### Scenario: 404 Not Found error
- **WHEN** a request is made to a non-existent endpoint `/api/v1/nonexistent`
- **THEN** the response status is `404`
- **THEN** the response body is JSON: `{ "type": "/errors/not-found", "title": "Not Found", "status": 404, "detail": "The requested resource was not found", "instance": "/api/v1/nonexistent" }`

#### Scenario: 401 Unauthorized error
- **WHEN** a request to a protected endpoint lacks a valid JWT token
- **THEN** the response status is `401`
- **THEN** the response body is JSON: `{ "type": "/errors/unauthorized", "title": "Unauthorized", "status": 401, "detail": "Missing or invalid authentication token", "instance": "/api/v1/protected" }`

#### Scenario: 403 Forbidden error
- **WHEN** a request is made with a valid JWT but insufficient roles
- **THEN** the response status is `403`
- **THEN** the response body is JSON: `{ "type": "/errors/forbidden", "title": "Forbidden", "status": 403, "detail": "You do not have permission to access this resource", "instance": "/api/v1/admin/users" }`

#### Scenario: 422 Validation Error (Pydantic)
- **WHEN** a POST request to `/api/v1/usuarios/` includes invalid data (e.g., email without @)
- **THEN** the response status is `422`
- **THEN** the response body follows RFC 7807 with `detail` containing validation errors array

### Requirement: Global exception handlers in FastAPI
The system SHALL register global exception handlers in FastAPI for HTTPException, RequestValidationError, and uncaught exceptions.

#### Scenario: HTTPException handler returns RFC 7807
- **WHEN** an endpoint raises `HTTPException(status_code=400, detail="Invalid input")`
- **THEN** the response is RFC 7807 formatted with `status: 400`, `title: "Bad Request"`, `detail: "Invalid input"`

#### Scenario: RequestValidationError handler returns RFC 7807
- **WHEN** FastAPI raises `RequestValidationError` due to invalid request body/params
- **THEN** the response is RFC 7807 formatted with `status: 422`, `title: "Validation Error"`, `detail` containing validation errors

#### Scenario: Uncaught exception handler (500)
- **WHEN** an unhandled exception occurs (e.g., `raise Exception("DB connection failed")`)
- **THEN** the response is RFC 7807 formatted with `status: 500`, `title: "Internal Server Error"`, `detail: "An unexpected error occurred"`
- **THEN** the actual exception detail is NOT exposed in production (security)
- **THEN** the exception is logged server-side for debugging

### Requirement: Instance field in RFC 7807
The `instance` field in RFC 7807 errors SHALL contain the request path (URL path) that caused the error.

#### Scenario: Instance field populated correctly
- **WHEN** a 404 error occurs on `/api/v1/productos/999`
- **THEN** the error response includes `"instance": "/api/v1/productos/999"`

#### Scenario: Instance field with query params
- **WHEN** a 400 error occurs on `/api/v1/productos?invalid_param=xyz`
- **THEN** the error response includes `"instance": "/api/v1/productos"` (path only, no query params)

### Requirement: Content-Type for error responses
All RFC 7807 error responses SHALL have `Content-Type: application/problem+json` as per RFC 7807.

#### Scenario: Correct Content-Type on error
- **WHEN** any error response is returned (4xx or 5xx)
- **THEN** the response includes header `Content-Type: application/problem+json`

#### Scenario: Default JSON Content-Type overridden
- **WHEN** FastAPI would normally return `application/json`
- **THEN** for errors, it returns `application/problem+json` instead

### Requirement: Business logic errors as HTTP exceptions
The system SHALL provide a way for business logic errors (e.g., insufficient stock) to be raised as HTTPException with appropriate status codes and RFC 7807 format.

#### Scenario: Business error raises HTTPException
- **WHEN** a service detects insufficient stock for a product
- **THEN** it raises `HTTPException(status_code=400, detail="Insufficient stock for product X")`
- **THEN** the global handler converts it to RFC 7807 format

#### Scenario: Custom error types for business logic
- **WHEN** a custom exception `InsufficientStockError(product_id, requested, available)` is raised
- **THEN** an exception handler catches it and raises `HTTPException(400, detail=f"Insufficient stock: requested {requested}, available {available}")`
