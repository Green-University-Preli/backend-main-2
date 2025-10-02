"""
FastAPI E-Waste Price Estimator Application
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from model.database import get_db, init_db, create_database
from model.ml_model import get_estimator
from model.bin_predictor import get_bin_predictor
from router import prediction, devices, prices, bin_prediction
from schema.schemas import HealthResponse

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="E-Waste Price Estimator API",
    description="API for estimating e-waste prices using machine learning",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(prediction.router, prefix="/api/v1")
app.include_router(devices.router, prefix="/api/v1")
app.include_router(prices.router, prefix="/api/v1")
app.include_router(bin_prediction.router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    try:
        logger.info("🚀 Starting E-Waste Price Estimator API...")
        
        # Create database if needed
        create_database()
        
        # Initialize database tables
        init_db()
        
        # Initialize ML models
        estimator = get_estimator()
        if estimator.is_loaded:
            logger.info("✅ E-waste price prediction model loaded successfully")
        else:
            logger.warning("⚠️ E-waste price prediction model failed to load")
        
        bin_predictor = get_bin_predictor()
        if bin_predictor.is_loaded:
            logger.info("✅ Bin fill prediction model loaded successfully")
        else:
            logger.warning("⚠️ Bin fill prediction model failed to load")
        
        logger.info("✅ Application startup complete")
        
    except Exception as e:
        logger.error(f"❌ Error during startup: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "E-Waste Price Estimator API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "api_base": "/api/v1"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint"""
    try:
        # Check database connection
        db.execute("SELECT 1")
        database_connected = True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        database_connected = False
    
    # Check ML models
    try:
        estimator = get_estimator()
        bin_predictor = get_bin_predictor()
        model_loaded = estimator.is_loaded and bin_predictor.is_loaded
    except Exception as e:
        logger.error(f"ML model check failed: {e}")
        model_loaded = False
    
    # Determine overall status
    status = "healthy" if database_connected and model_loaded else "unhealthy"
    
    return HealthResponse(
        status=status,
        timestamp=datetime.now(),
        database_connected=database_connected,
        model_loaded=model_loaded
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )