from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "ml_retraining",
    broker=settings.celery_broker_url,
    backend=settings.celery_backend_url,
    include=[
        "app.tasks.monitor",
        "app.tasks.retrain",
        "app.tasks.deploy"
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
)

# Periodic task schedule
celery_app.conf.beat_schedule = {
    "check-model-performance-every-2-minutes": {
        "task": "app.tasks.monitor.check_model_performance",
        "schedule": crontab(minute="*/2"),  # Every 2 minutes
    }
}

celery_app.conf.timezone = 'UTC'
