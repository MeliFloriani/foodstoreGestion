## Why

El proyecto Food Store necesita una base estructura para comenzar el desarrollo. Sin un scaffolding inicial清晰o, el equipo no tiene un punto de partida común — cada módulo del backend y cada feature del frontend necesitan carpetas bien definidas para mantener consistencia y permitir que múltiples desarrolladores trabajen sin colisiones. Este change establece la fundación sobre la que se построит todo el sistema.

## What Changes

- **Backend**: Estructura feature-first con carpetas por módulo (`auth/`, `usuarios/`, `productos/`, `categorias/`, `ingredientes/`, `pedidos/`, `pagos/`, `direcciones/`, `admin/`, `refreshtokens/`), cada una con sus archivos `model.py`, `schemas.py`, `repository.py`, `service.py`, `router.py`
- **Frontend**: Estructura Feature-Sliced Design (FSD) con carpetas `app/`, `pages/`, `widgets/`, `features/`, `entities/`, `shared/`
- **.gitignore**: Exclusiones para `.env`, `__pycache__/`, `node_modules/`, `.venv/`, `*.pyc`, `dist/`, `.DS_Store`
- **README.md raíz**: Instrucciones básicas de setup (clonar, instalar, ejecutar)

## Capabilities

### New Capabilities

- **project-structure**: Define la estructura de carpetas del monorepo para backend (feature-first) y frontend (FSD), incluyendo convenciones de nombres y ubicación de archivos por capa

## Impact

- Backend: nueva carpeta `backend/app/` con estructura feature-first
- Frontend: nueva carpeta `frontend/src/` con estructura FSD
- Raíz: `.gitignore` y `README.md`