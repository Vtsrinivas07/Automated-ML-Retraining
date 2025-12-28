"""
API endpoint for retrieving current model information and status.
"""
import json
from fastapi import APIRouter, HTTPException
from app.core.config import METADATA_PATH, MODEL_PATH

router = APIRouter(prefix="/api", tags=["model"])


@router.get("/model/info")
async def get_model_info():
    """
    Get current deployed model information.
    
    Returns:
        Model metadata including accuracy, training timestamp, and deployment status
    """
    if not METADATA_PATH.exists():
        return {
            "status": "no_model",
            "message": "No model has been deployed yet",
            "accuracy": None,
            "trained_at": None
        }
    
    try:
        with open(METADATA_PATH, 'r') as f:
            metadata = json.load(f)
        
        return {
            "status": "deployed",
            "message": "Model is currently deployed",
            "accuracy": metadata.get("accuracy"),
            "trained_at": metadata.get("trained_at"),
            "model_exists": MODEL_PATH.exists()
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to read model metadata: {str(e)}"
        )


@router.get("/model/health")
async def model_health_check():
    """
    Health check endpoint for model service.
    
    Returns:
        Service health status
    """
    return {
        "status": "healthy",
        "service": "ml-retraining-service",
        "model_deployed": MODEL_PATH.exists(),
        "metadata_available": METADATA_PATH.exists()
    }
