"""
Big Data Sensor API - Main Application
Sistema de monitoreo de sensores eléctricos con ML y procesamiento en tiempo real.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import asyncio
import logging

from app.controllers.sensor_controller import (
    router as sensor_router,
    get_websocket_manager
)
from app.services.sensor_service import SensorService
from app.infrastructure.database import init_db
from app.config.settings import get_settings

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Crear aplicación FastAPI
app = FastAPI(
    title="Big Data Sensor API",
    version="2.0.0",
    description="""
    API para monitoreo de sensores eléctricos con características de Big Data:

    - **Procesamiento ETL** de datos con Dask
    - **Modelo predictivo** de consumo eléctrico con Machine Learning
    - **Streaming en tiempo real** via WebSockets
    - **Detección de anomalías** automática
    - **Analytics** y estadísticas agregadas
    """,
    contact={
        "name": "Proyecto Big Data",
        "email": "support@bigdata.com",
    },
    license_info={
        "name": "MIT",
    }
)

# Configurar CORS para permitir conexiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios exactos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(sensor_router)

# Instancia global del servicio
sensor_service = SensorService()


@app.on_event("startup")
async def startup_event():
    """
    Eventos al iniciar la aplicación:
    1. Inicializar base de datos (crear tablas si no existen)
    2. Iniciar simulador de datos cada 10 segundos
    """
    logger.info("=== INICIANDO BIG DATA SENSOR API ===")

    # Inicializar base de datos
    try:
        init_db()
        logger.info("✓ Base de datos inicializada")
    except Exception as e:
        logger.error(f"Error inicializando base de datos: {e}")

    # Iniciar emisor automático de datos con WebSocket
    logger.info("Iniciando simulador de datos (cada 10 segundos)...")
    websocket_manager = get_websocket_manager()
    asyncio.create_task(sensor_service.start_auto_emitter(websocket_manager))

    logger.info("=== API INICIADA EXITOSAMENTE ===")
    logger.info(f"Documentación disponible en: http://{settings.APP_HOST}:{settings.APP_PORT}/docs")


@app.on_event("shutdown")
async def shutdown_event():
    """Eventos al cerrar la aplicación"""
    logger.info("Cerrando Big Data Sensor API...")


@app.get("/")
def root():
    """Root endpoint con información de la API"""
    return {
        "message": "Big Data Sensor API - Running",
        "version": "2.0.0",
        "status": "healthy",
        "features": [
            "ETL con Dask",
            "Machine Learning Predictivo",
            "WebSocket Streaming",
            "Detección de Anomalías",
            "PostgreSQL con índices optimizados"
        ],
        "endpoints": {
            "docs": "/docs",
            "health": "/api/sensors/health",
            "dashboard": "/api/sensors/stats/dashboard",
            "websocket": "/api/sensors/ws"
        }
    }


@app.get("/health")
def health():
    """Health check endpoint"""
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": "Big Data Sensor API",
            "version": "2.0.0"
        }
    )
