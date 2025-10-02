"""
FastAPI router for waste bin fill prediction endpoints
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import datetime

from model.bin_predictor import get_bin_predictor
from schema.schemas import (
    BinPredictionRequest,
    BinPredictionResponse,
    ModelStatusResponse
)

router = APIRouter(prefix="/bins", tags=["Waste Bin Prediction"])

@router.post("/predict", response_model=BinPredictionResponse)
async def predict_bin_fill_time(request: BinPredictionRequest):
    """
    Predict when a waste bin will be full based on current fill level and environmental factors
    
    This endpoint takes bin data and predicts the time until the bin will be full,
    along with the current status (Safe, Nearly Full, or Overflowing).
    """
    try:
        # Get bin predictor
        predictor = get_bin_predictor()
        
        # Convert request to dict
        bin_data = request.dict()
        
        # Make prediction
        prediction_result = predictor.predict_fill_time(bin_data)
        
        return BinPredictionResponse(**prediction_result)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Prediction error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@router.get("/model/status", response_model=ModelStatusResponse)
async def get_bin_model_status():
    """Get the current status of the bin prediction ML models"""
    try:
        predictor = get_bin_predictor()
        status_info = predictor.get_model_status()
        
        return ModelStatusResponse(
            is_loaded=status_info["is_loaded"],
            model_path=status_info["model_dir"],
            loaded_at=status_info["loaded_at"],
            status="Ready" if status_info["is_loaded"] else "Not Loaded"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting bin model status: {str(e)}"
        )

@router.post("/model/reload")
async def reload_bin_models():
    """Reload the bin prediction ML models"""
    try:
        predictor = get_bin_predictor()
        predictor.load_models()
        
        return {
            "message": "Bin prediction models reloaded successfully",
            "is_loaded": predictor.is_loaded,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reloading bin models: {str(e)}"
        )

@router.get("/predict/demo")
async def demo_bin_prediction():
    """
    Demo endpoint with sample bin data for testing
    """
    try:
        # Sample bin data
        sample_data = BinPredictionRequest(
            bin_id="BIN_001",
            current_fill_level_percent=65.0,
            dustbin_capacity_liters=120.0,
            fill_rate_per_hour=5.2,
            temperature_c=25.0,
            precipitation_mm=0.0,
            foot_traffic_level="Medium",
            is_holiday=0
        )
        
        # Make prediction
        prediction = await predict_bin_fill_time(sample_data)
        
        return {
            "message": "Demo prediction successful",
            "sample_input": sample_data.dict(),
            "prediction": prediction.dict()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Demo prediction failed: {str(e)}"
        )