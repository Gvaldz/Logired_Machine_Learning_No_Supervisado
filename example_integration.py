"""
Ejemplo: Integración entre Go API y ML Microservice

Este script demuestra cómo:
1. Obtener stats del conductor desde Go API (GET /drivers/:id/stats)
2. Hacer una inferencia con el ML microservice (POST /api/v1/infer)
"""

import requests
import json
from typing import Dict, Any

# Configuración
GO_API_URL = "http://localhost:8080"
ML_API_URL = "http://localhost:8000"
DRIVER_ID = 27
JWT_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhcHByb3ZlZCI6dHJ1ZSwiZW1haWwiOiJhdHVuQGdtYWlsLmNvbSIsImV4cCI6NDkzNjI4MTI2MywidXNlcl9pZCI6MjcsInVzZXJ0eXBlIjoyfQ.wNUFTwtvRldC3XpCSK-wMKD-1MKHlZ4uICTtcVwehTM"  # Reemplazar con token real


def get_driver_stats(driver_id: int, token: str) -> Dict[str, Any]:
    """Obtener estadísticas del conductor desde Go API"""
    try:
        response = requests.get(
            f"{GO_API_URL}/drivers/{driver_id}/stats",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        response.raise_for_status()
        return response.json()["stats"]
    except requests.exceptions.RequestException as e:
        print(f"❌ Error al obtener stats: {e}")
        return None


def make_inference(stats: Dict[str, Any]) -> Dict[str, Any]:
    """Hacer inferencia con ML microservice"""
    try:
        response = requests.post(
            f"{ML_API_URL}/api/v1/infer",
            json=stats,
            timeout=5
        )
        
        # 👇 NUEVO: Si da error 422, imprimimos el detalle exacto que manda FastAPI
        if response.status_code == 422:
            print("🚨 DETALLE DEL ERROR DE VALIDACIÓN:")
            print(json.dumps(response.json(), indent=2))
            
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error al hacer inferencia: {e}")
        return None

def check_ml_health() -> bool:
    """Verificar que el ML microservice esté disponible"""
    try:
        response = requests.get(
            f"{ML_API_URL}/api/v1/health",
            timeout=5
        )
        data = response.json()
        if data.get("status") == "healthy":
            print("✅ ML Microservice: HEALTHY")
            print(f"   - Model loaded: {data.get('model_loaded')}")
            print(f"   - Database connected: {data.get('database_connected')}")
            return True
        else:
            print(f"⚠️  ML Microservice: {data.get('status').upper()}")
            return False
    except Exception as e:
        print(f"❌ ML Microservice no disponible: {e}")
        return False


def main():
    """Flujo completo de integración"""
    print("=" * 60)
    print("LogiRed: Integración Go API + ML Microservice")
    print("=" * 60)

    # 1. Verificar disponibilidad del ML microservice
    print("\n1️⃣  Verificando ML Microservice...")
    if not check_ml_health():
        print("❌ ML Microservice no disponible. Abortando.")
        return

    # 2. Obtener stats del conductor
    print(f"\n2️⃣  Obteniendo stats del conductor {DRIVER_ID}...")
    stats = get_driver_stats(DRIVER_ID, JWT_TOKEN)
    if stats is None:
        print("❌ No se pudieron obtener stats. Verifica el token y que el Go API esté corriendo.")
        return

    print("✅ Stats obtenidos:")
    print(json.dumps(stats, indent=2, default=str))

    # 3. Hacer inferencia
    print(f"\n3️⃣  Haciendo inferencia con el modelo K-Means...")
    inference = make_inference(stats)
    if inference is None:
        print("❌ Error en inferencia.")
        return

    print("✅ Inferencia completada:")
    print(json.dumps(inference, indent=2, default=str))

    # 4. Interpretar resultados
    print("\n4️⃣  Interpretación de resultados:")
    cluster = inference.get("cluster")
    label = inference.get("cluster_label")
    confidence = inference.get("confidence", 0)

    cluster_descriptions = {
        0: "conductor de ELITE - Rating excelente, muchos viajes completados, confiable",
        1: "conductor CONFIABLE - Rating bueno, operando normalmente",
        2: "conductor en DESARROLLO - Rating bajo o nuevo, requiere seguimiento"
    }

    print(f"   Cluster: {cluster} ({label})")
    print(f"   Descripción: {cluster_descriptions.get(cluster, 'Unknown')}")
    print(f"   Confianza: {confidence:.1%}")

    # 5. Recomendaciones
    print("\n5️⃣  Recomendaciones:")
    if cluster == 0:
        print("   ✨ Este conductor puede mostrar prioritariamente en listados")
        print("   ✨ Es candidato para incentivos especiales")
    elif cluster == 1:
        print("   ✓ Conductor confiable, operando dentro de parámetros normales")
    else:
        print("   ⚠️  Monitoreardatos este conductor")
        print("   ⚠️  Considerar capacitación o seguimiento")

    print("\n" + "=" * 60)
    print("✨ Integración completada exitosamente")
    print("=" * 60)


if __name__ == "__main__":
    main()
