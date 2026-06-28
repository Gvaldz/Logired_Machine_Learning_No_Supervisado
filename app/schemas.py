from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class InferenceRequest(BaseModel):
    """Request para inferencia del modelo"""
    driver_id: int = Field(..., gt=0, description="ID del conductor")
    rating: float = Field(..., ge=0, le=5, description="Rating del conductor (0-5)")
    total_trips_completed: int = Field(..., ge=0, description="Viajes completados")
    total_trips_cancelled: int = Field(..., ge=0, description="Viajes cancelados")
    response_time_minutes: float = Field(..., ge=0, description="...")
    days_in_platform: int = Field(..., ge=0, description="...")
    vehicle_count: int = Field(..., ge=0, description="Cantidad de vehículos")
    documents_verified: bool = Field(..., description="¿Documentos verificados?")

    class Config:
        schema_extra = {
            "example": {
                "driver_id": 27,
                "rating": 4.8,
                "total_trips_completed": 150,
                "total_trips_cancelled": 5,
                "response_time_minutes": 2.5,
                "days_in_platform": 180,
                "vehicle_count": 1,
                "documents_verified": True
            }
        }


class InferenceResponse(BaseModel):
    """Response de inferencia"""
    inference_id: str = Field(..., description="ID único de la inferencia")
    driver_id: int = Field(..., description="ID del conductor")
    cluster: int = Field(..., description="Cluster asignado (0-2)")
    cluster_label: str = Field(..., description="Etiqueta del cluster")
    confidence: float = Field(..., description="Confianza de la predicción")
    timestamp: datetime = Field(..., description="Timestamp de la inferencia")
    features_processed: int = Field(..., description="Número de features procesadas")

    class Config:
        from_attributes = True


class InferenceHistoryResponse(BaseModel):
    """Response del historial de inferencias"""
    total_inferences: int
    limit: int
    offset: int
    inferences: list[InferenceResponse]


class HealthResponse(BaseModel):
    """Response del health check"""
    status: str
    model_loaded: bool
    database_connected: bool
    version: str
