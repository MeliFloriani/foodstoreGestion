## Context

El proyecto Food Store es un monorepo con dos partes diferenciadas:
- **Backend**: Python + FastAPI + SQLModel
- **Frontend**: React + TypeScript + Vite

Cada parte necesita una estructura de carpetas consistente que permita:
- Desarrollo paralelo por múltiples personas
- Escalabilidad sin refactorización masiva
- Separación clara de responsabilidades por capa

## Goals / Non-Goals

**Goals:**
- Establecer estructura feature-first en backend con carpetas por módulo funcional
- Establecer estructura FSD en frontend con capas horizontales y features verticales
- Crear `.gitignore` que excluya archivos sensibles y de build
- Crear `README.md` con instrucciones básicas de setup

**Non-Goals:**
- No incluye código de aplicación (solo andamiaje)
- No configura herramientas de build (queda para cambios posteriores)
- No establece configuración de CI/CD

## Decisiones

### Estructura Backend: Feature-First vs Layered

Elegimos **feature-first** sobre layered tradicional porque:
- Mantiene código relacionado juntos (model + schemas + repository + service + router en una carpeta)
- Facilita agregar nuevas features sin tocar múltiples carpetas
- Alineado con la documentación del PDF del integrador

Estructura por módulo:
```
backend/app/
├── auth/
│   ├── model.py
│   ├── schemas.py
│   ├── repository.py
│   ├── service.py
│   └── router.py
├── categorias/
├── productos/
└── ...
```

### Estructura Frontend: Feature-Sliced Design

Elegimos **FSD** porque:
- Separación clara entre UI (pages, widgets) y lógica (features, entities)
- Evita el síndrome de "todo en src/"
- Convenciones claras de imports (solo capas inferiores)

Estructura por capa:
```
frontend/src/
├── app/
├── pages/
├── widgets/
├── features/
├── entities/
└── shared/
```

### Convenciones de Nombres

- **Backend**: snake_case para archivos (`model.py`, `repository.py`)
- **Frontend**: camelCase para archivos de lógica, PascalCase para componentes React
- Ambos: kebab-case para URLs y rutas

## Risks / Trade-offs

- [Risk] Estructura muy granular al inicio → Mitigación: changes posteriores pueden refactorizar si no funciona
- [Risk] curva de aprendizaje para equipos sin FSD → Mitigación: convenciones documentadas en README

## Migration Plan

1. Crear carpetas vacías según estructura
2. Agregar `__init__.py` en cada carpeta backend
3. Crear archivos ejemplo simples si es necesario
4. Commit inicial con estructura vacía