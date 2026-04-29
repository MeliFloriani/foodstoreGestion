from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.config import settings
from app.core.errors import (
    add_exception_handlers,
    BusinessError,
    NotFoundError,
    InsufficientStockError,
)
from fastapi.responses import JSONResponse
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Food Store API",
    version="1.0.0",
    description="API for Food Store delivery application"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add custom exception handlers
add_exception_handlers(app)

# Placeholder for routers - will be imported when modules are implemented
# from app.auth.router import router as auth_router
# from app.usuarios.router import router as usuarios_router
# from app.productos.router import router as productos_router
# from app.categorias.router import router as categorias_router
# from app.ingredientes.router import router as ingredientes_router
# from app.pedidos.router import router as pedidos_router
# from app.pagos.router import router as pagos_router
# from app.direcciones.router import router as direcciones_router
# from app.admin.router import router as admin_router
# from app.refreshtokens.router import router as refreshtokens_router

# Register routers under /api/v1 prefix
# app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
# app.include_router(usuarios_router, prefix="/api/v1/usuarios", tags=["usuarios"])
# app.include_router(productos_router, prefix="/api/v1/productos", tags=["productos"])
# app.include_router(categorias_router, prefix="/api/v1/categorias", tags=["categorias"])
# app.include_router(ingredientes_router, prefix="/api/v1/ingredientes", tags=["ingredientes"])
# app.include_router(pedidos_router, prefix="/api/v1/pedidos", tags=["pedidos"])
# app.include_router(pagos_router, prefix="/api/v1/pagos", tags=["pagos"])
# app.include_router(direcciones_router, prefix="/api/v1/direcciones", tags=["direcciones"])
# app.include_router(admin_router, prefix="/api/v1/admin", tags=["admin"])
# app.include_router(refreshtokens_router, prefix="/api/v1/refreshtokens", tags=["refreshtokens"])

@app.on_event("startup")
async def startup_event():
    try:
        from app.core.database import engine
        from sqlmodel import SQLModel
        from app.core.seed import seed_data
        from sqlalchemy import text
        
        # Create tables
        async with engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
        
        # Seed initial data
        await seed_data()
        
        # Test connection
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")

@app.get("/")
async def root():
    return {"message": "Food Store API is running"}
