"""
API endpoint for submitting model performance metrics.
Triggers retraining check when metrics fall below threshold.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.tasks.monitor import check_model_performance

router = APIRouter(prefix="/api", tags=["metrics"])


class MetricsRequest(BaseModel):
    """Model performance metrics submission"""
    accuracy: float = Field(..., ge=0.0, le=1.0, description="Model accuracy score (0-1)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "accuracy": 0.78
            }
        }


@router.post("/metrics")
async def submit_metrics(metrics: MetricsRequest):
    """
    Submit current model performance metrics.
    
    If accuracy is below threshold, triggers a performance check
    that may initiate model retraining.
    
    Args:
        metrics: Performance metrics including accuracy
        
    Returns:
        Confirmation message and current metric values
    """
    try:
        # Trigger async performance check
        check_model_performance.delay()
        
        return {
            "status": "success",
            "message": "Metrics received and performance check triggered",
            "submitted_accuracy": metrics.accuracy
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process metrics: {str(e)}"
        )
