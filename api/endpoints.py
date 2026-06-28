from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
import logging

from app.database import get_db, check_db_connection
from app.schemas import (
    InferenceRequest, InferenceResponse, InferenceHistoryResponse, HealthResponse
)
from app.inference import get_model, model
from api.models import Inference
from config.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["inference"])


# ─── POST /infer ────────────────────────────────────────────────────────────

@router.post("/infer", response_model=InferenceResponse, status_code=201)
async def infer(
    request: InferenceRequest,
    db: Session = Depends(get_db)
):
    """
    Realizar inferencia del modelo K-Means

    - **driver_id**: ID del conductor (> 0)
    - **rating**: Rating del conductor (0-5)
    - **total_trips_completed**: Viajes completados (>= 0)
    - **total_trips_cancelled**: Viajes cancelados (>= 0)
    - **response_time_minutes**: Tiempo de respuesta en minutos (> 0)
    - **days_in_platform**: Días en la plataforma (> 0)
    - **vehicle_count**: Cantidad de vehículos (>= 0)
    - **documents_verified**: ¿Documentos verificados?

    Retorna el cluster (0=Premium, 1=Confiable, 2=Regular) y confianza
    """
    try:
        # Obtener modelo
        ml_model = get_model()

        # Realizar predicción
        prediction = ml_model.predict(request)

        # Guardar en BD
        db_inference = Inference(
            inference_id=prediction["inference_id"],
            driver_id=prediction["driver_id"],
            input_data=prediction["input_data"],
            cluster=prediction["cluster"],
            cluster_label=prediction["cluster_label"],
            confidence=prediction["confidence"],
            created_at=prediction["timestamp"]
        )
        db.add(db_inference)
        db.commit()
        db.refresh(db_inference)

        logger.info(f"✅ Inferencia guardada: {prediction['inference_id']}")

        return InferenceResponse(**prediction)

    except ValueError as e:
        logger.error(f"❌ Error de validación: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Error en inferencia: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Error en inferencia")


# ─── GET /history ────────────────────────────────────────────────────────────

@router.get("/history", response_model=InferenceHistoryResponse)
async def get_history(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    driver_id: int = Query(None, gt=0),
    db: Session = Depends(get_db)
):
    """
    Obtener historial de inferencias

    - **limit**: Número máximo de resultados (1-500, default: 50)
    - **offset**: Desplazamiento (default: 0)
    - **driver_id**: Filtrar por ID del conductor (opcional)

    Retorna lista paginada de inferencias
    """
    try:
        query = db.query(Inference).order_by(desc(Inference.created_at))

        # Filtrar por driver_id si se proporciona
        if driver_id:
            query = query.filter(Inference.driver_id == driver_id)

        # Contar total
        total = query.count()

        # Aplicar paginación
        inferences = query.offset(offset).limit(limit).all()

        return InferenceHistoryResponse(
            total_inferences=total,
            limit=limit,
            offset=offset,
            inferences=[InferenceResponse.from_orm(inf) for inf in inferences]
        )

    except Exception as e:
        logger.error(f"❌ Error al obtener historial: {e}")
        raise HTTPException(status_code=500, detail="Error al obtener historial")


# ─── GET /health ────────────────────────────────────────────────────────────

@router.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """
    Verificar estado del microservicio

    Retorna:
    - **status**: "healthy" si todo está bien
    - **model_loaded**: Si el modelo está cargado
    - **database_connected**: Si la BD está conectada
    - **version**: Versión de la API
    """
    model_ok = model.loaded
    db_ok = check_db_connection()

    status = "healthy" if model_ok and db_ok else "degraded"

    return HealthResponse(
        status=status,
        model_loaded=model_ok,
        database_connected=db_ok,
        version=settings.APP_VERSION
    )
