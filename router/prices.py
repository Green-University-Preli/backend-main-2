"""
FastAPI router for metal price management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from model.database import get_db
from model.models import MetalPrice
from schema.schemas import (
    MetalPriceCreate, 
    MetalPriceResponse
)

router = APIRouter(prefix="/prices", tags=["Metal Prices"])

@router.post("/", response_model=MetalPriceResponse)
async def create_metal_prices(
    prices: MetalPriceCreate,
    db: Session = Depends(get_db)
):
    """Create/Update current metal prices"""
    try:
        # Deactivate all existing prices
        db.query(MetalPrice).update({"is_active": 0})
        
        # Create new active price entry
        db_prices = MetalPrice(
            gold_price_usd_per_g=prices.gold_price_usd_per_g,
            silver_price_usd_per_g=prices.silver_price_usd_per_g,
            copper_price_usd_per_g=prices.copper_price_usd_per_g,
            palladium_price_usd_per_g=prices.palladium_price_usd_per_g,
            is_active=1
        )
        
        db.add(db_prices)
        db.commit()
        db.refresh(db_prices)
        
        return db_prices
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating metal prices: {str(e)}"
        )

@router.get("/current", response_model=MetalPriceResponse)
async def get_current_prices(
    db: Session = Depends(get_db)
):
    """Get current active metal prices"""
    try:
        current_prices = db.query(MetalPrice).filter(
            MetalPrice.is_active == 1
        ).order_by(MetalPrice.effective_date.desc()).first()
        
        if not current_prices:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No current metal prices found"
            )
        
        return current_prices
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching current prices: {str(e)}"
        )

@router.get("/history", response_model=List[MetalPriceResponse])
async def get_price_history(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get historical metal prices"""
    try:
        prices = db.query(MetalPrice).order_by(
            MetalPrice.effective_date.desc()
        ).limit(limit).all()
        
        return prices
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching price history: {str(e)}"
        )

@router.put("/current", response_model=MetalPriceResponse)
async def update_current_prices(
    prices: MetalPriceCreate,
    db: Session = Depends(get_db)
):
    """Update current metal prices (same as create - deactivates old, creates new)"""
    return await create_metal_prices(prices, db)