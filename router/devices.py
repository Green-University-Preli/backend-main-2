"""
FastAPI router for device management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from model.database import get_db
from model.models import Device
from schema.schemas import (
    DeviceCreate, 
    DeviceResponse, 
    DeviceListResponse
)

router = APIRouter(prefix="/devices", tags=["Devices"])

@router.post("/", response_model=DeviceResponse)
async def create_device(
    device: DeviceCreate,
    db: Session = Depends(get_db)
):
    """Create a new device in the database"""
    try:
        # Check if device already exists
        existing_device = db.query(Device).filter(
            Device.device_type == device.device_type,
            Device.brand == device.brand,
            Device.model == device.model,
            Device.year == device.year
        ).first()
        
        if existing_device:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Device already exists: {device.brand} {device.model} ({device.year})"
            )
        
        # Create new device
        db_device = Device(**device.dict())
        db.add(db_device)
        db.commit()
        db.refresh(db_device)
        
        return db_device
        
    except Exception as e:
        if "already exists" in str(e):
            raise e
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating device: {str(e)}"
        )

@router.get("/", response_model=DeviceListResponse)
async def get_devices(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=100, description="Items per page"),
    device_type: Optional[str] = Query(None, description="Filter by device type"),
    brand: Optional[str] = Query(None, description="Filter by brand"),
    db: Session = Depends(get_db)
):
    """Get list of devices with pagination and filtering"""
    try:
        # Build query
        query = db.query(Device)
        
        if device_type:
            query = query.filter(Device.device_type == device_type)
        if brand:
            query = query.filter(Device.brand == brand)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        devices = query.offset((page - 1) * per_page).limit(per_page).all()
        
        return DeviceListResponse(
            devices=devices,
            total=total,
            page=page,
            per_page=per_page
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching devices: {str(e)}"
        )

@router.get("/device-types", response_model=List[str])
async def get_unique_device_types(db: Session = Depends(get_db)):
    """Get all unique device types from the devices table"""
    try:
        # Query for distinct device types
        device_types = db.query(Device.device_type).distinct().all()
        
        # Extract the device type strings from the query result
        unique_types = [device_type[0] for device_type in device_types]
        
        return sorted(unique_types)  # Return sorted list
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching device types: {str(e)}"
        )

@router.get("/brands/{device_type}", response_model=List[str])
async def get_brands_by_device_type(
    device_type: str,
    db: Session = Depends(get_db)
):
    """Get all unique brands for a specific device type"""
    try:
        # Query for distinct brands filtered by device type
        brands = db.query(Device.brand).filter(
            Device.device_type == device_type
        ).distinct().all()
        
        if not brands:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No brands found for device type: {device_type}"
            )
        
        # Extract the brand strings from the query result
        unique_brands = [brand[0] for brand in brands]
        
        return sorted(unique_brands)  # Return sorted list
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching brands for device type {device_type}: {str(e)}"
        )

@router.get("/models/{device_type}/{brand}", response_model=List[str])
async def get_models_by_device_type_and_brand(
    device_type: str,
    brand: str,
    db: Session = Depends(get_db)
):
    """Get all unique models for a specific device type and brand combination"""
    try:
        # Query for distinct models filtered by device type and brand
        models = db.query(Device.model).filter(
            Device.device_type == device_type,
            Device.brand == brand
        ).distinct().all()
        
        if not models:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No models found for device type: {device_type} and brand: {brand}"
            )
        
        # Extract the model strings from the query result
        unique_models = [model[0] for model in models]
        
        return sorted(unique_models)  # Return sorted list
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching models for {device_type} - {brand}: {str(e)}"
        )

@router.get("/years/{device_type}/{brand}/{model}", response_model=List[int])
async def get_years_by_device_type_brand_and_model(
    device_type: str,
    brand: str,
    model: str,
    db: Session = Depends(get_db)
):
    """Get all unique years for a specific device type, brand, and model combination"""
    try:
        # Query for distinct years filtered by device type, brand, and model
        years = db.query(Device.year).filter(
            Device.device_type == device_type,
            Device.brand == brand,
            Device.model == model
        ).distinct().all()
        
        if not years:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No years found for device: {device_type} - {brand} - {model}"
            )
        
        # Extract the year integers from the query result
        unique_years = [year[0] for year in years]
        
        return sorted(unique_years, reverse=True)  # Return sorted list (newest first)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching years for {device_type} - {brand} - {model}: {str(e)}"
        )

@router.get("/search", response_model=List[DeviceResponse])
async def search_devices(
    q: str = Query(..., min_length=1, description="Search query"),
    db: Session = Depends(get_db)
):
    """Search devices by brand, model, or device type"""
    try:
        devices = db.query(Device).filter(
            (Device.brand.ilike(f"%{q}%")) |
            (Device.model.ilike(f"%{q}%")) |
            (Device.device_type.ilike(f"%{q}%"))
        ).limit(20).all()
        
        return devices
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error searching devices: {str(e)}"
        )

@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific device by ID"""
    try:
        device = db.query(Device).filter(Device.id == device_id).first()
        
        if not device:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Device with ID {device_id} not found"
            )
        
        return device
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching device: {str(e)}"
        )

@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    device_update: DeviceCreate,
    db: Session = Depends(get_db)
):
    """Update a specific device"""
    try:
        device = db.query(Device).filter(Device.id == device_id).first()
        
        if not device:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Device with ID {device_id} not found"
            )
        
        # Update device fields
        for field, value in device_update.dict().items():
            setattr(device, field, value)
        
        db.commit()
        db.refresh(device)
        
        return device
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating device: {str(e)}"
        )

@router.delete("/{device_id}")
async def delete_device(
    device_id: int,
    db: Session = Depends(get_db)
):
    """Delete a specific device"""
    try:
        device = db.query(Device).filter(Device.id == device_id).first()
        
        if not device:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Device with ID {device_id} not found"
            )
        
        db.delete(device)
        db.commit()
        
        return {"message": f"Device {device_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting device: {str(e)}"
        )