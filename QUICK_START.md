# 🚀 QUICK START - LogiRed ML Microservice

## 5 Pasos para Empezar

### Paso 1: Preparar el ambiente

```bash
# Crear ambiente virtual
python -m venv venv

# Activar (Windows)
venv\Scripts\activate

# Activar (Linux/Mac)
source venv/bin/activate
```

### Paso 2: Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paso 3: Generar modelo K-Means

```bash
python train_model.py
```

Esto crea `models/kmeans_model.pkl` automáticamente ✅

### Paso 4: Configurar variables (opcional)

```bash
cp .env.example .env
# Editar .env si necesitas cambiar HOST, PORT, BD, etc.
```

### Paso 5: Iniciar servidor

```bash
python main.py
```

**✅ Servidor corriendo en:** http://localhost:8000

---

## 📚 Usar la API

### Ver documentación interactiva
```
http://localhost:8000/docs
```

### Test rápido (Postman / curl)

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

**Respuesta esperada:**
```json
{
  "inference_id": "uuid",
  "driver_id": 27,
  "cluster": 0,
  "cluster_label": "Premium",
  "confidence": 0.92
}
```

---

## 🐳 Alternativa: Docker

### Build & Run

```bash
docker build -t logired-ml:1.0 .
docker run -p 8001:8000 logired-ml:1.0
```

**API en:** http://localhost:8001

### O con Docker Compose

```bash
docker-compose up -d
```

---

## 🔗 Integración con Go API

Ver `example_integration.py` para flujo completo:

```bash
python example_integration.py
```

---

## 🧪 Verificar que todo funciona

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Debe responder:
# {"status":"healthy","model_loaded":true,"database_connected":true}
```

---

## ❓ Problemas comunes

### "Model not found"
```bash
python train_model.py  # Generar modelo
```

### "Port 8000 already in use"
```bash
# Cambiar puerto en .env o:
uvicorn main:app --port 8001
```

### "Database error"
```bash
# Usar SQLite (default) o configurar PostgreSQL en .env
```

---

## 📊 Próximos pasos

1. ✅ ML microservice corriendo
2. ✅ Go API en puerto 8080 (GET /drivers/:id/stats)
3. ✅ Integración: Go → ML para inferencias
4. ✅ Monitoreo y métricas en producción

---

**¡Listo!** 🎉 El microservicio está activo y listo para usar.
