## ADDED Requirements

### Requirement: Backend feature-first structure
The backend SHALL follow the feature-first directory structure where each module contains all its files (model.py, schemas.py, repository.py, service.py, router.py) in a single folder.

#### Scenario: Create new module
- **WHEN** a developer creates a new module (e.g., "reportes")
- **THEN** the system creates a folder `backend/app/reportes/` with all five files inside

#### Scenario: Module imports
- **WHEN** a router needs to call a service
- **THEN** it imports from `..service import ...Service` (relative path, same module)

### Requirement: Frontend FSD structure
The frontend SHALL follow Feature-Sliced Design with clear separation between pages, widgets, features, entities, and shared layers.

#### Scenario: Create new feature
- **WHEN** a developer creates a new feature (e.g., "checkout")
- **THEN** the system creates `frontend/src/features/checkout/` with its components and hooks

#### Scenario: Layer import rules
- **WHEN** code in features layer needs shared utilities
- **THEN** it imports from `../../shared/` (downward only, never upward)

### Requirement: Git ignore configuration
The system SHALL exclude from version control: environment files, cache directories, dependencies, and build artifacts.

#### Scenario: Sensitive file protection
- **WHEN** a developer commits with uncommitted .env file
- **THEN** git rejects the file and shows it in .gitignore

### Requirement: README setup instructions
The root README SHALL contain clear setup instructions for new developers to get running.

#### Scenario: New developer setup
- **WHEN** a new developer clones the repository
- **THEN** the README guides them through: clone → install backend deps → install frontend deps → run