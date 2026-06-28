from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from config.settings import settings
from app.database import init_db, check_db_connection
from app.inference import model
from api.endpoints import router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ─── Startup / Shutdown ──────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Context manager para startup y shutdown"""
    # Startup
    logger.info("🚀 Iniciando LogiRed ML Microservice...")

    # Inicializar BD
    db_ok = init_db()
    if not db_ok:
        logger.warning("⚠️  BD inicializada con problemas")

    # Verificar conexión a BD
    check_db_connection()

    # Verificar modelo
    if model.loaded:
        logger.info("✅ Modelo K-Means cargado correctamente")
    else:
        logger.error("❌ No se pudo cargar el modelo K-Means")

    logger.info("✨ Microservicio listo!")

    yield

    # Shutdown
    logger.info("🛑 Apagando microservicio...")


# ─── FastAPI App ────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    description="Microservicio de ML para clasificación de conductores usando K-Means",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(router)


# ─── Endpoints raíz ──────────────────────────────────────────────────────────

@app.get("/", tags=["root"])
async def root():
    """Endpoint raíz"""
    return {
        "message": "LogiRed ML Microservice",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/api/v1/health"
    }


# ─── Punto de entrada ────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    logger.info(f"Iniciando servidor en {settings.API_HOST}:{settings.API_PORT}")

    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
