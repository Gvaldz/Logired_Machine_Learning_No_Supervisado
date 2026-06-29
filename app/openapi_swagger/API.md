# LogiRed ML Microservice - Documentación API

## Descripción General

Microservicio de Machine Learning para clasificación automática de conductores usando K-Means clustering.

- **Base URL:** `http://localhost:8000`
- **Versión:** 1.0.0
- **Documentación interactiva:** http://localhost:8000/docs (Swagger UI)

---

## 🔌 Endpoints

### 1. Health Check

**GET** `/api/v1/health`

Verifica disponibilidad del servicio, modelo y base de datos.

**Respuesta (200 OK):**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "database_connected": true,
  "version": "1.0.0"
}