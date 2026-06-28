import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Base
    APP_NAME = "LogiRed ML Microservice"
    APP_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "False") == "True"

    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./logired_ml.db"
    )

    # API
    API_HOST = os.getenv("API_HOST", "127.0.0.1")
    API_PORT = int(os.getenv("API_PORT", "8000"))

    # Go API connection (for validation)
    GO_API_URL = os.getenv("GO_API_URL", "http://localhost:8080")
    GO_API_TOKEN = os.getenv("GO_API_TOKEN", "")

    # Model
    MODEL_PATH = os.getenv("MODEL_PATH", "./models/kmeans_model.pkl")

    # Inference
    INFERENCE_TIMEOUT = int(os.getenv("INFERENCE_TIMEOUT", "5"))

settings = Settings()
