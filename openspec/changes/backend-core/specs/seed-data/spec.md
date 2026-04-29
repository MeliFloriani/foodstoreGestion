## ADDED Requirements

### Requirement: Seed data script for initial database data
The system SHALL provide a seed script (`app/core/seed.py` or similar) that inserts initial data required for the application to function: roles, order states, payment methods, and an admin user. The script SHALL be idempotent (safe to run multiple times).

#### Scenario: Seed script inserts 4 roles
- **WHEN** the seed script runs against an empty database
- **THEN** the `rol` table contains 4 records: ADMIN (id=1), STOCK (id=2), PEDIDOS (id=3), CLIENT (id=4)

#### Scenario: Seed script inserts 6 order states
- **WHEN** the seed script runs against an empty database
- **THEN** the `estado_pedido` table contains 6 records: PENDIENTE, CONFIRMADO, EN_PREPARACION, EN_CAMINO, ENTREGADO, CANCELADO

#### Scenario: Seed script inserts payment methods
- **WHEN** the seed script runs against an empty database
- **THEN** the `forma_pago` table contains records: EFECTIVO, TARJETA, MERCADOPAGO, TRANSFERENCIA (or similar)

#### Scenario: Seed script inserts admin user
- **WHEN** the seed script runs against an empty database
- **THEN** the `usuario` table contains one admin user with email `admin@foodstore.com`
- **THEN** the admin user has a securely hashed password (not plaintext)
- **THEN** the admin user is assigned the ADMIN role in `usuario_rol` table

#### Scenario: Seed script is idempotent (roles)
- **WHEN** the seed script runs twice
- **THEN** the `rol` table still contains exactly 4 records (no duplicates)
- **THEN** the script checks for existing data before inserting (e.g., `SELECT COUNT(*) FROM rol`)

#### Scenario: Seed script is idempotent (admin user)
- **WHEN** the seed script runs twice
- **THEN** the `usuario` table contains exactly one admin user with email `admin@foodstore.com`
- **THEN** no duplicate admin user is created

### Requirement: Seed data CLI command
The system SHALL provide a way to run the seed script via CLI (e.g., `python -m app.core.seed` or a Makefile target).

#### Scenario: Running seed via Python module
- **WHEN** `python -m app.core.seed` is executed with `DATABASE_URL` set
- **THEN** the seed script connects to the database and inserts data
- **THEN** it prints "Seed data inserted successfully" on completion

#### Scenario: Seed script handles missing DATABASE_URL
- **WHEN** `python -m app.core.seed` is executed without `DATABASE_URL` set
- **THEN** it prints an error message and exits with a non-zero code

### Requirement: Seed data uses transactions
The seed script SHALL wrap all inserts in a database transaction, rolling back on any error.

#### Scenario: Seed script rollback on error
- **WHEN** the seed script encounters an error during insertion (e.g., duplicate key violates constraint)
- **THEN** all changes are rolled back (no partial data inserted)
- **THEN** the script prints the error and exits

#### Scenario: Seed script commits on success
- **WHEN** the seed script completes all insertions successfully
- **THEN** the transaction is committed
- **THEN** data is visible in the database after script completion
