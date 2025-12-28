from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "current_model.pkl"
METADATA_PATH = BASE_DIR / "models" / "metadata.json"

# Performance threshold for triggering retraining
ACCURACY_THRESHOLD = 0.85

# Celery configuration
CELERY_BROKER_URL = "amqp://guest:guest@rabbitmq:5672//"
CELERY_BACKEND_URL = "rpc://"

class Settings(BaseSettings):
    """Application settings"""
    app_name: str = "ML Retraining Service"
    accuracy_threshold: float = ACCURACY_THRESHOLD
    celery_broker_url: str = CELERY_BROKER_URL
    celery_backend_url: str = CELERY_BACKEND_URL
    
    class Config:
        env_file = ".env"

settings = Settings()
