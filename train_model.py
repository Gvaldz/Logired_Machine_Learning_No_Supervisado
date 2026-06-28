"""
Script para entrenar y guardar el modelo K-Means

Datos sintéticos para demostración:
- Cluster 0 (Premium): Rating alto, muchos viajes, pocas cancelaciones
- Cluster 1 (Confiable): Rating medio-alto, viajes normales
- Cluster 2 (Regular): Rating bajo, pocos viajes o muchas cancelaciones
"""

import numpy as np
import pickle
import os
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear directorio models si no existe
os.makedirs("models", exist_ok=True)

# ─── Generar datos sintéticos ────────────────────────────────────────────────

np.random.seed(42)

# Cluster 0: Premium (rating alto, muchos viajes, pocas cancelaciones)
cluster_0 = np.column_stack([
    np.random.uniform(4.5, 5.0, 50),           # rating
    np.random.randint(100, 300, 50),           # total_trips
    np.random.randint(0, 5, 50),               # cancelled_trips
    np.random.uniform(1.0, 3.0, 50),           # response_time
    np.random.randint(60, 365, 50),            # days_in_platform
    np.ones(50),                                # vehicle_count
    np.ones(50)                                 # documents_verified
])

# Cluster 1: Confiable (rating medio-alto, viajes normales)
cluster_1 = np.column_stack([
    np.random.uniform(3.5, 4.5, 50),           # rating
    np.random.randint(30, 100, 50),            # total_trips
    np.random.randint(2, 10, 50),              # cancelled_trips
    np.random.uniform(2.5, 5.0, 50),           # response_time
    np.random.randint(10, 180, 50),            # days_in_platform
    np.ones(50),                                # vehicle_count
    np.ones(50)                                 # documents_verified
])

# Cluster 2: Regular (rating bajo o nuevo)
cluster_2 = np.column_stack([
    np.random.uniform(2.0, 3.5, 50),           # rating
    np.random.randint(0, 30, 50),              # total_trips
    np.random.randint(5, 20, 50),              # cancelled_trips
    np.random.uniform(4.0, 10.0, 50),          # response_time
    np.random.randint(0, 30, 50),              # days_in_platform
    np.ones(50),                                # vehicle_count
    np.random.randint(0, 2, 50)                # documents_verified
])

# Combinar datos
X = np.vstack([cluster_0, cluster_1, cluster_2])

logger.info(f"📊 Dataset creado: {X.shape[0]} muestras, {X.shape[1]} features")

# ─── Normalizar datos ────────────────────────────────────────────────────────

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

logger.info("✅ Datos normalizados")

# ─── Entrenar K-Means ────────────────────────────────────────────────────────

kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10,
    max_iter=300
)

kmeans.fit(X_scaled)

logger.info(f"✅ Modelo K-Means entrenado")
logger.info(f"   Inércia: {kmeans.inertia_:.4f}")
logger.info(f"   Centroides:\n{kmeans.cluster_centers_}")

# ─── Evaluar ─────────────────────────────────────────────────────────────────

from sklearn.metrics import silhouette_score

score = silhouette_score(X_scaled, kmeans.labels_)
logger.info(f"   Silhouette Score: {score:.4f}")

# ─── Guardar modelo ──────────────────────────────────────────────────────────

model_data = {
    'model': kmeans,
    'scaler': scaler,
    'n_clusters': 3,
    'n_features': X.shape[1],
    'cluster_labels': {
        0: 'Premium',
        1: 'Confiable',
        2: 'Regular'
    }
}

with open("models/kmeans_model.pkl", 'wb') as f:
    pickle.dump(model_data, f)

logger.info("✅ Modelo guardado en models/kmeans_model.pkl")

# ─── Prueba del modelo ───────────────────────────────────────────────────────

logger.info("\n🧪 Prueba del modelo:")

# Test case 1: Conductor Premium
test_premium = np.array([
    [4.9, 250, 2, 1.5, 200, 1, 1]  # rating, trips, cancelled, response_time, days, vehicle, verified
])
test_premium_scaled = scaler.transform(test_premium)
pred_premium = kmeans.predict(test_premium_scaled)[0]
logger.info(f"   Test Premium → Cluster {pred_premium} (esperado: 0)")

# Test case 2: Conductor Confiable
test_confiable = np.array([
    [4.0, 60, 5, 3.5, 90, 1, 1]
])
test_confiable_scaled = scaler.transform(test_confiable)
pred_confiable = kmeans.predict(test_confiable_scaled)[0]
logger.info(f"   Test Confiable → Cluster {pred_confiable} (esperado: 1)")

# Test case 3: Conductor Regular
test_regular = np.array([
    [2.5, 10, 8, 7.0, 15, 1, 0]
])
test_regular_scaled = scaler.transform(test_regular)
pred_regular = kmeans.predict(test_regular_scaled)[0]
logger.info(f"   Test Regular → Cluster {pred_regular} (esperado: 2)")

logger.info("\n✨ Modelo listo para usar!")
