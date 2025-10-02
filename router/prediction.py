"""
FastAPI router for price prediction endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import json
from datetime import datetime

from model.database import get_db
from model.models import Device, MetalPrice, PredictionLog
from model.ml_model import get_estimator
from schema.schemas import (
    PredictionRequest, 
    PredictionResponse, 
    ModelStatusResponse
)

router = APIRouter(prefix="/predict", tags=["Prediction"])

@router.post("/price", response_model=PredictionResponse)
async def predict_price(
    request: PredictionRequest,
    db: Session = Depends(get_db)
):
    """
    Predict e-waste price based on user input
    
    This endpoint takes minimal user input and fetches device specifications
    and current metal prices from the database to make predictions.
    """
    try:
        # 1. Find device in database
        device = db.query(Device).filter(
            Device.device_type == request.device_type.value,
            Device.brand == request.brand.value,
            Device.model == request.model,
            Device.year == request.year
        ).first()
        
        if not device:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Device not found: {request.brand.value} {request.model} ({request.year})"
            )
        
        # 2. Get current metal prices
        current_prices = db.query(MetalPrice).filter(
            MetalPrice.is_active == 1
        ).order_by(MetalPrice.effective_date.desc()).first()
        
        if not current_prices:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Current metal prices not found. Please update metal prices first."
            )
        
        # 3. Prepare data for ML model
        device_data = {
            'Device_type': request.device_type.value,
            'Brand': request.brand.value,
            'Model': request.model,
            'Year': request.year,
            'Age_years': request.age_years,
            'Condition': request.condition.value,
            'Weight_kg': device.weight_kg,
            'Screen_size_inches': device.screen_size_inches,
            'Battery_capacity_Wh': device.battery_capacity_wh,
            'Original_MSRP_USD': device.original_msrp_usd,
            'Gold_content_g': device.gold_content_g,
            'Silver_content_g': device.silver_content_g,
            'Copper_content_g': device.copper_content_g,
            'Palladium_content_g': device.palladium_content_g,
            'Location_State': device.location_state,
            'Current_gold_price_USD_per_g': current_prices.gold_price_usd_per_g,
            'Current_silver_price_USD_per_g': current_prices.silver_price_usd_per_g,
            'Current_copper_price_USD_per_g': current_prices.copper_price_usd_per_g,
            'Current_palladium_price_USD_per_g': current_prices.palladium_price_usd_per_g
        }
        
        # 4. Get ML model and predict
        estimator = get_estimator()
        predicted_price = estimator.estimate_price(device_data)
        
        # 5. Log the prediction
        prediction_log = PredictionLog(
            device_type=request.device_type.value,
            brand=request.brand.value,
            model=request.model,
            year=request.year,
            age_years=request.age_years,
            condition=request.condition.value,
            predicted_price=predicted_price,
            input_data=json.dumps(device_data)
        )
        
        db.add(prediction_log)
        db.commit()
        db.refresh(prediction_log)
        
        # 6. Return response
        return PredictionResponse(
            estimated_price=predicted_price,
            device_type=request.device_type.value,
            brand=request.brand.value,
            model=request.model,
            year=request.year,
            age_years=request.age_years,
            condition=request.condition.value,
            prediction_id=prediction_log.id,
            predicted_at=prediction_log.predicted_at
        )
        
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
async def get_model_status():
    """Get the current status of the ML model"""
    try:
        estimator = get_estimator()
        status_info = estimator.get_model_status()
        
        return ModelStatusResponse(
            is_loaded=status_info["is_loaded"],
            model_path=status_info["model_path"],
            loaded_at=status_info["loaded_at"],
            status="Ready" if status_info["is_loaded"] else "Not Loaded"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting model status: {str(e)}"
        )

@router.post("/model/reload")
async def reload_model():
    """Reload the ML model"""
    try:
        estimator = get_estimator()
        estimator.load_model()
        
        return {
            "message": "Model reloaded successfully",
            "is_loaded": estimator.is_loaded,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error reloading model: {str(e)}"
        )