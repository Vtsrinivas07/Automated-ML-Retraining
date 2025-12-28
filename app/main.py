"""
Main FastAPI application for Automated ML Model Retraining Service.

This service provides:
- REST API for model metrics submission
- Model information and health endpoints
- Automated performance monitoring via Celery
- Asynchronous model retraining when performance degrades
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.metrics import router as metrics_router
from app.api.model import router as model_router

# Initialize FastAPI application
app = FastAPI(
    title="Automated ML Model Retraining Service",
    description="Production-grade MLOps service for automated model monitoring and retraining",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(metrics_router)
app.include_router(model_router)


@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "service": "Automated ML Model Retraining Service",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "metrics": "/api/metrics",
            "model_info": "/api/model/info",
            "health": "/api/model/health"
        }
    }


@app.get("/health")
async def health_check():
    """General service health check"""
    return {
        "status": "healthy",
        "service": "ml-retraining-api"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
