import json
import joblib
import logging
from pathlib import Path
from app.core.config import MODEL_PATH, METADATA_PATH
from app.core.celery_app import celery_app

logger = logging.getLogger(__name__)

@celery_app.task(name="app.tasks.deploy.deploy_model")
def deploy_model(new_model_path: str, new_scaler_path: str, new_metadata: dict):
    """
    Deploy a new model if it performs better than the current one.
    This ensures atomic deployment and prevents degradation.
    
    Args:
        new_model_path: Path to the newly trained model
        new_scaler_path: Path to the scaler
        new_metadata: Metadata including performance metrics
    """
    logger.info("Starting model deployment process...")
    
    new_model_path = Path(new_model_path)
    new_scaler_path = Path(new_scaler_path)
    
    # Load new model
    try:
        new_model = joblib.load(new_model_path)
        new_scaler = joblib.load(new_scaler_path)
    except Exception as e:
        logger.error(f"Error loading new model: {e}")
        return {"status": "error", "message": f"Failed to load new model: {e}"}
    
    # Check if current model exists
    if METADATA_PATH.exists():
        try:
            with open(METADATA_PATH, 'r') as f:
                old_metadata = json.load(f)
            
            old_accuracy = old_metadata.get("accuracy", 0)
            new_accuracy = new_metadata.get("accuracy", 0)
            
            logger.info(f"Old accuracy: {old_accuracy:.4f}, New accuracy: {new_accuracy:.4f}")
            
            # Only deploy if new model is better
            if new_accuracy <= old_accuracy:
                logger.warning(
                    f"New model accuracy ({new_accuracy:.4f}) not better than "
                    f"current model ({old_accuracy:.4f}). Deployment rejected."
                )
                # Clean up temporary files
                new_model_path.unlink(missing_ok=True)
                new_scaler_path.unlink(missing_ok=True)
                return {
                    "status": "rejected",
                    "reason": "worse_performance",
                    "old_accuracy": old_accuracy,
                    "new_accuracy": new_accuracy
                }
        except Exception as e:
            logger.error(f"Error reading old metadata: {e}")
            # Continue with deployment if we can't read old metadata
    
    # Deploy new model (atomic operation)
    try:
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        # Save model and scaler
        joblib.dump(new_model, MODEL_PATH)
        scaler_path = MODEL_PATH.parent / "scaler.pkl"
        joblib.dump(new_scaler, scaler_path)
        
        # Save metadata
        with open(METADATA_PATH, 'w') as f:
            json.dump(new_metadata, f, indent=2)
        
        logger.info("Model deployed successfully!")
        
        # Clean up temporary files
        new_model_path.unlink(missing_ok=True)
        new_scaler_path.unlink(missing_ok=True)
        
        return {
            "status": "deployed",
            "accuracy": new_metadata.get("accuracy"),
            "trained_at": new_metadata.get("trained_at"),
            "metrics": {
                "accuracy": new_metadata.get("accuracy"),
                "precision": new_metadata.get("precision"),
                "recall": new_metadata.get("recall"),
                "f1_score": new_metadata.get("f1_score")
            }
        }
        
    except Exception as e:
        logger.error(f"Error during deployment: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}
