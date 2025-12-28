import json
import joblib
import logging
from datetime import datetime
from pathlib import Path
from app.core.config import MODEL_PATH, METADATA_PATH
from app.core.celery_app import celery_app
from app.ml.train import train_model, get_model_info
from app.ml.evaluate import evaluate_model

logger = logging.getLogger(__name__)

@celery_app.task(name="app.tasks.retrain.retrain_model", bind=True)
def retrain_model(self):
    """
    Retrain the ML model and save to temporary location.
    The deploy task will handle atomic deployment.
    """
    logger.info(f"Starting model retraining (Task ID: {self.request.id})...")
    
    try:
        # Train new model
        logger.info("Training new model...")
        model, X_test, y_test, scaler = train_model()
        
        # Evaluate model
        logger.info("Evaluating model performance...")
        metrics = evaluate_model(model, X_test, y_test)
        
        logger.info(f"New model metrics: {metrics}")
        
        # Save to temporary location
        temp_model_path = MODEL_PATH.parent / f"temp_model_{self.request.id}.pkl"
        temp_scaler_path = MODEL_PATH.parent / f"temp_scaler_{self.request.id}.pkl"
        
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        joblib.dump(model, temp_model_path)
        joblib.dump(scaler, temp_scaler_path)
        
        logger.info(f"Model saved to {temp_model_path}")
        
        # Prepare metadata
        model_info = get_model_info(model)
        metadata = {
            **metrics,
            "trained_at": datetime.utcnow().isoformat(),
            "task_id": self.request.id,
            "model_info": model_info
        }
        
        # Trigger deployment
        logger.info("Triggering model deployment...")
        from app.tasks.deploy import deploy_model
        deploy_model.delay(
            str(temp_model_path),
            str(temp_scaler_path),
            metadata
        )
        
        return {
            "status": "success",
            "metrics": metrics,
            "temp_model_path": str(temp_model_path)
        }
        
    except Exception as e:
        logger.error(f"Error during retraining: {e}", exc_info=True)
        raise
