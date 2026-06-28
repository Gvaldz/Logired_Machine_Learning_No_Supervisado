import pickle
import logging
import numpy as np
from config.settings import settings
from app.schemas import InferenceRequest
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

# Etiquetas de clusters
CLUSTER_LABELS = {
    0: "Premium",
    1: "Confiable",
    2: "Regular"
}


class MLModel:
    """Clase para manejar el modelo K-Means"""

    def __init__(self):
        self.model = None
        self.scaler = None
        self.loaded = False
        self.load_model()

    def load_model(self):
        """Cargar modelo K-Means preentrenado"""
        try:
            with open(settings.MODEL_PATH, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.scaler = data['scaler']
            self.loaded = True
            logger.info(f"✅ Modelo cargado desde {settings.MODEL_PATH}")
        except FileNotFoundError:
            logger.error(f"❌ Modelo no encontrado en {settings.MODEL_PATH}")
            self.loaded = False
        except Exception as e:
            logger.error(f"❌ Error al cargar modelo: {e}")
            self.loaded = False

    def preprocess(self, request: InferenceRequest) -> np.ndarray:
        """Preprocesar datos de entrada"""
        # Extraer features en el orden correcto
        features = np.array([
            request.rating,
            request.total_trips_completed,
            request.total_trips_cancelled,
            request.response_time_minutes,
            request.days_in_platform,
            request.vehicle_count,
            1 if request.documents_verified else 0
        ]).reshape(1, -1)

        # Normalizar con el scaler entrenado
        if self.scaler:
            features = self.scaler.transform(features)

        return features

    def predict(self, request: InferenceRequest) -> dict:
        """Realizar predicción con K-Means"""
        if not self.loaded or self.model is None:
            raise Exception("Modelo no cargado")

        try:
            # Preprocesar
            features = self.preprocess(request)

            # Predicción
            cluster = int(self.model.predict(features)[0])
            cluster_label = CLUSTER_LABELS.get(cluster, "Unknown")

            # Calcular confianza (distancia al centroide)
            distances = self.model.transform(features)[0]
            min_distance = distances[cluster]
            max_distance = max(distances)
            confidence = 1 - (min_distance / (max_distance + 1e-9))
            confidence = float(np.clip(confidence, 0, 1))

            logger.info(f"✅ Predicción exitosa para conductor {request.driver_id}: cluster={cluster}")

            return {
                "inference_id": str(uuid.uuid4()),
                "driver_id": request.driver_id,
                "cluster": cluster,
                "cluster_label": cluster_label,
                "confidence": round(confidence, 4),
                "timestamp": datetime.utcnow(),
                "features_processed": 7,
                "input_data": request.dict()
            }

        except Exception as e:
            logger.error(f"❌ Error en predicción: {e}")
            raise


# Instancia global del modelo
model = MLModel()


def get_model():
    """Dependency para acceder al modelo"""
    if not model.loaded:
        raise Exception("Modelo no disponible")
    return model
