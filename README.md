# 🤖 LogiRed ML Microservice

Microservicio de Machine Learning para clasificación de conductores usando K-Means Clustering.

## 📋 Requisitos

- Python 3.10+
- PostgreSQL (opcional, SQLite por defecto)
- Docker (opcional)

## 🚀 Instalación

### 1. Clonar/descargar el proyecto

```bash
cd logired-ml-microservice
```

### 2. Crear ambiente virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Generar modelo K-Means

```bash
python train_model.py
```

Esto creará `models/kmeans_model.pkl` con datos sintéticos de demostración.

### 5. Configurar variables de entorno

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env según tu configuración
```

### 6. Iniciar el servidor

```bash
# Desarrollo (con reload)
python main.py

# O con uvicorn directamente
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

El servidor estará disponible en: http://localhost:8000

## 📚 Documentación de API

### Swagger UI

```
GET http://localhost:8000/docs
```

### Endpoints

#### 1. POST /api/v1/infer

**Realizar inferencia del modelo**

```bash
curl -X POST http://localhost:8000/api/v1/infer \
  -H "Content-Type: application/json" \
  -d '{
    "driver_id": 27,
    "rating": 4.8,
    "total_trips_completed": 150,
    "total_trips_cancelled": 5,
    "response_time_minutes": 2.5,
    "days_in_platform": 180,
    "vehicle_count": 1,
    "documents_verified": true
  }'
```

**Response (201 Created):**
```json
{
  "inference_id": "uuid-string",
  "driver_id": 27,
  "cluster": 0,
  "cluster_label": "Premium",
  "confidence": 0.92,
  "timestamp": "2026-06-28T14:30:00",
  "features_processed": 7
}
```

#### 2. GET /api/v1/history

**Obtener historial de inferencias**

```bash
# Últimas 50 inferencias
curl http://localhost:8000/api/v1/history

# Filtrar por conductor
curl "http://localhost:8000/api/v1/history?driver_id=27"

# Paginación
curl "http://localhost:8000/api/v1/history?limit=100&offset=50"
```

**Response (200 OK):**
```json
{
  "total_inferences": 245,
  "limit": 50,
  "offset": 0,
  "inferences": [
    {
      "inference_id": "uuid-1",
      "driver_id": 27,
      "cluster": 0,
      "cluster_label": "Premium",
      "confidence": 0.92,
      "timestamp": "2026-06-28T14:30:00",
      "features_processed": 7
    },
    ...
  ]
}
```

#### 3. GET /api/v1/health

**Verificar estado del microservicio**

```bash
curl http://localhost:8000/api/v1/health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "database_connected": true,
  "version": "1.0.0"
}
```

## 🐳 Docker

### Build

```bash
docker build -t logired-ml:1.0 .
```

### Run

```bash
docker run -p 8001:8000 logired-ml:1.0
```

### Docker Compose

```bash
docker-compose up -d
```

El servicio estará en: http://localhost:8001

## 📊 Clusters Explicados

| Cluster | Label | Características |
|---------|-------|-----------------|
| **0** | Premium | Rating alto (4.5+), muchos viajes (100+), pocas cancelaciones (<5%) |
| **1** | Confiable | Rating medio-alto (3.5-4.5), viajes normales (30-100) |
| **2** | Regular | Rating bajo (<3.5), pocos viajes o muchas cancelaciones |

## 🔧 Configuración

### Variables de Entorno

```
DEBUG=False                          # Modo debug
API_HOST=127.0.0.1                  # Host de la API
API_PORT=8000                        # Puerto de la API
DATABASE_URL=sqlite:///./logired_ml.db  # URL de BD
GO_API_URL=http://localhost:8080    # URL de Go API
GO_API_TOKEN=<token>                # JWT token (opcional)
MODEL_PATH=./models/kmeans_model.pkl # Ruta del modelo
INFERENCE_TIMEOUT=5                  # Timeout en segundos
```

## 📈 Base de Datos

### Schema

```sql
CREATE TABLE inferences (
    id INTEGER PRIMARY KEY,
    inference_id VARCHAR(50) UNIQUE,
    driver_id INTEGER,
    input_data JSON,
    cluster INTEGER,
    cluster_label VARCHAR(50),
    confidence FLOAT,
    created_at DATETIME
);

CREATE INDEX idx_driver_id ON inferences(driver_id);
CREATE INDEX idx_created_at ON inferences(created_at);
```

## 🔗 Integración con Go API

El Go API (`GET /drivers/:id/stats`) proporciona los datos necesarios:

```python
import requests

# Obtener stats del conductor desde Go API
response = requests.get(
    "http://localhost:8080/drivers/27/stats",
    headers={"Authorization": "Bearer <token>"}
)
stats = response.json()["stats"]

# Hacer inferencia
ml_response = requests.post(
    "http://localhost:8000/api/v1/infer",
    json=stats
)
```

## 🧪 Tests

```bash
# Próximamente
pytest tests/
```

## 📝 Endpoints para ML

El modelo espera 7 features normalizados:

1. **rating** (float): Rating del conductor (0-5)
2. **total_trips_completed** (int): Viajes completados
3. **total_trips_cancelled** (int): Viajes cancelados
4. **response_time_minutes** (float): Tiempo de respuesta promedio
5. **days_in_platform** (int): Días en la plataforma
6. **vehicle_count** (int): Cantidad de vehículos
7. **documents_verified** (bool): Documentos verificados (0/1)

## 🤝 Contribuir

Cambios directos al repositorio.

## 📄 Licencia

MIT

## ✨ Autor

LogiRed Team - Universidad Politécnica de Chiapas

---

**API Status**: ✅ Healthy
**Model**: K-Means (k=3)
**Last Updated**: 2026-06-28
