## ADDED Requirements

### Requirement: Core config module with environment variables
The system SHALL provide a `core/config.py` module using Pydantic BaseSettings to read environment variables: DATABASE_URL, SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS, and ENVIRONMENT.

#### Scenario: Config loads from environment variables
- **WHEN** the application starts with a `.env` file containing `DATABASE_URL=postgresql://user:pass@localhost/foodstore`
- **THEN** `config.DATABASE_URL` equals `postgresql://user:pass@localhost/foodstore`

#### Scenario: Config has default values
- **WHEN** `ACCESS_TOKEN_EXPIRE_MINUTES` is not set in environment
- **THEN** `config.ACCESS_TOKEN_EXPIRE_MINUTES` defaults to 30

#### Scenario: SECRET_KEY validation
- **WHEN** `SECRET_KEY` is not set in environment
- **THEN** the application raises a configuration error on startup (SECRET_KEY is required)

### Requirement: Core database module with engine and session
The system SHALL provide a `core/database.py` module with SQLModel engine, session factory, and a `get_session()` dependency for FastAPI.

#### Scenario: Database engine creation
- **WHEN** the application starts with a valid `DATABASE_URL`
- **THEN** a SQLModel engine is created with the configured URL
- **THEN** the engine uses `echo=True` in development environment

#### Scenario: Session factory provides database sessions
- **WHEN** a FastAPI endpoint depends on `get_session()`
- **THEN** a new SQLModel Session is created for that request
- **THEN** the session is automatically closed after the request completes

#### Scenario: Database session dependency injection
- **WHEN** an endpoint function includes `session: Session = Depends(get_session)`
- **THEN** FastAPI injects a valid database session

### Requirement: Core security module with JWT and password hashing
The system SHALL provide a `core/security.py` module with functions: `hash_password(password)`, `verify_password(plain_password, hashed_password)`, `create_access_token(data, expires_delta)`, `decode_access_token(token)`.

#### Scenario: Password hashing
- **WHEN** `hash_password("mysecretpassword")` is called
- **THEN** it returns a bcrypt-hashed string starting with `$2b$`
- **THEN** the same password hashed twice produces different hashes (due to random salt)

#### Scenario: Password verification
- **WHEN** `verify_password("mysecretpassword", hash_password("mysecretpassword"))` is called
- **THEN** it returns `True`

#### Scenario: Password verification fails with wrong password
- **WHEN** `verify_password("wrongpassword", hash_password("mysecretpassword"))` is called
- **THEN** it returns `False`

#### Scenario: Access token creation
- **WHEN** `create_access_token({"sub": "user@example.com"}, timedelta(minutes=30))` is called
- **THEN** it returns a JWT string with 3 parts separated by dots
- **THEN** the token payload contains `sub: "user@example.com"` and `exp` (expiration)

#### Scenario: Access token decoding
- **WHEN** a valid token is decoded with `decode_access_token(token)`
- **THEN** it returns the original payload `{"sub": "user@example.com"}`

#### Scenario: Access token decoding fails with invalid token
- **WHEN** `decode_access_token("invalid.token.string")` is called
- **THEN** it raises a JWT validation error (e.g., `JWTError` or `ExpiredSignatureError`)

### Requirement: Core module exports
The `core/__init__.py` SHALL export key functions/classes for easy imports across modules.

#### Scenario: Core module importable from other modules
- **WHEN** a module does `from app.core import config, get_session, hash_password`
- **THEN** no ImportError is raised
- **THEN** the imported objects are the correct ones from their respective modules
