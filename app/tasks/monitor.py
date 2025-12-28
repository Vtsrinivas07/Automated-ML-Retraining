import json
import logging
from app.core.config import METADATA_PATH, settings
from app.core.lock import retraining_lock
from app.core.celery_app import celery_app

logger = logging.getLogger(__name__)

@celery_app.task(name="app.tasks.monitor.check_model_performance")
def check_model_performance():
    """
    Periodic task to check model performance and trigger retraining if needed.
    This task runs every 2 minutes via Celery Beat.
    """
    logger.info("Checking model performance...")
    
    # Check if model metadata exists
    if not METADATA_PATH.exists():
        logger.warning("No model metadata found. Triggering initial training...")
        if retraining_lock.can_retrain():
            from app.tasks.retrain import retrain_model
            retrain_model.delay()
            return {"status": "initial_training_triggered"}
        else:
            time_remaining = retraining_lock.get_time_until_next_retrain()
            logger.info(f"Retraining on cooldown. {time_remaining:.0f}s remaining")
            return {"status": "cooldown", "time_remaining": time_remaining}
    
    # Load current model metadata
    try:
        with open(METADATA_PATH, 'r') as f:
            metadata = json.load(f)
    except Exception as e:
        logger.error(f"Error reading metadata: {e}")
        return {"status": "error", "message": str(e)}
    
    current_accuracy = metadata.get("accuracy", 0)
    logger.info(f"Current model accuracy: {current_accuracy:.4f}")
    
    # Check if performance is below threshold
    if current_accuracy < settings.accuracy_threshold:
        logger.warning(
            f"Model accuracy {current_accuracy:.4f} below threshold "
            f"{settings.accuracy_threshold:.4f}"
        )
        
        if retraining_lock.can_retrain():
            logger.info("Triggering model retraining...")
            from app.tasks.retrain import retrain_model
            retrain_model.delay()
            return {
                "status": "retraining_triggered",
                "current_accuracy": current_accuracy,
                "threshold": settings.accuracy_threshold
            }
        else:
            time_remaining = retraining_lock.get_time_until_next_retrain()
            logger.info(f"Retraining on cooldown. {time_remaining:.0f}s remaining")
            return {"status": "cooldown", "time_remaining": time_remaining}
    
    return {
        "status": "ok",
        "current_accuracy": current_accuracy,
        "threshold": settings.accuracy_threshold
    }
