"""
Pydantic schemas for E-Waste Price Estimator API
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class DeviceType(str, Enum):
    """Supported device types"""
    LAPTOP = "Laptop"
    SMARTPHONE = "Smartphone"
    TABLET = "Tablet"
    DESKTOP = "Desktop"
    MONITOR = "Monitor"

class Condition(str, Enum):
    """Device condition options"""
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"
    NON_FUNCTIONAL = "Non-functional"
    DAMAGED = "Damaged"

class Brand(str, Enum):
    """Supported brands"""
    APPLE = "Apple"
    DELL = "Dell"
    HP = "HP"
    LENOVO = "Lenovo"
    SAMSUNG = "Samsung"
    ASUS = "Asus"
    LG = "LG"
    SONY = "Sony"

# ============================================================================
# REQUEST SCHEMAS
# ============================================================================

class PredictionRequest(BaseModel):
    """Request schema for price prediction - user input only"""
    device_type: DeviceType = Field(..., description="Type of device")
    brand: Brand = Field(..., description="Device brand")
    model: str = Field(..., min_length=1, max_length=200, description="Device model")
    year: int = Field(..., ge=1990, le=2025, description="Manufacturing year")
    age_years: int = Field(..., ge=0, le=50, description="Age of the device in years")
    condition: Condition = Field(..., description="Current condition of the device")

class DeviceCreate(BaseModel):
    """Schema for creating a new device in database"""
    device_type: str = Field(..., description="Type of device")
    brand: str = Field(..., description="Device brand")
    model: str = Field(..., description="Device model")
    year: int = Field(..., description="Manufacturing year")
    weight_kg: float = Field(..., gt=0, description="Weight in kilograms")
    screen_size_inches: float = Field(..., gt=0, description="Screen size in inches")
    battery_capacity_wh: float = Field(..., ge=0, description="Battery capacity in Wh")
    original_msrp_usd: float = Field(..., gt=0, description="Original MSRP in USD")
    gold_content_g: float = Field(..., ge=0, description="Gold content in grams")
    silver_content_g: float = Field(..., ge=0, description="Silver content in grams")
    copper_content_g: float = Field(..., ge=0, description="Copper content in grams")
    palladium_content_g: float = Field(..., ge=0, description="Palladium content in grams")
    location_state: str = Field(..., min_length=2, max_length=10, description="State code (e.g., TX, CA)")

class MetalPriceCreate(BaseModel):
    """Schema for creating/updating metal prices"""
    gold_price_usd_per_g: float = Field(..., gt=0, description="Gold price per gram in USD")
    silver_price_usd_per_g: float = Field(..., gt=0, description="Silver price per gram in USD")
    copper_price_usd_per_g: float = Field(..., gt=0, description="Copper price per gram in USD")
    palladium_price_usd_per_g: float = Field(..., gt=0, description="Palladium price per gram in USD")

# ============================================================================
# RESPONSE SCHEMAS
# ============================================================================

class PredictionResponse(BaseModel):
    """Response schema for price prediction"""
    estimated_price: float = Field(..., description="Estimated price in USD")
    device_type: str
    brand: str
    model: str
    year: int
    age_years: int
    condition: str
    prediction_id: Optional[int] = Field(None, description="Prediction log ID")
    predicted_at: datetime

    class Config:
        from_attributes = True

class DeviceResponse(BaseModel):
    """Response schema for device information"""
    id: int
    device_type: str
    brand: str
    model: str
    year: int
    weight_kg: float
    screen_size_inches: float
    battery_capacity_wh: float
    original_msrp_usd: float
    gold_content_g: float
    silver_content_g: float
    copper_content_g: float
    palladium_content_g: float
    location_state: str
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class MetalPriceResponse(BaseModel):
    """Response schema for metal prices"""
    id: int
    gold_price_usd_per_g: float
    silver_price_usd_per_g: float
    copper_price_usd_per_g: float
    palladium_price_usd_per_g: float
    effective_date: datetime
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True

class DeviceListResponse(BaseModel):
    """Response schema for device list"""
    devices: List[DeviceResponse]
    total: int
    page: int
    per_page: int

class PredictionLogResponse(BaseModel):
    """Response schema for prediction log"""
    id: int
    device_type: str
    brand: str
    model: str
    year: int
    age_years: int
    condition: str
    predicted_price: float
    predicted_at: datetime

    class Config:
        from_attributes = True

class ModelStatusResponse(BaseModel):
    """Response schema for model status"""
    is_loaded: bool
    model_path: str
    loaded_at: Optional[str]
    status: str

class HealthResponse(BaseModel):
    """Response schema for health check"""
    status: str
    timestamp: datetime
    database_connected: bool
    model_loaded: bool

# ============================================================================
# WASTE BIN PREDICTION SCHEMAS
# ============================================================================

class FootTrafficLevel(str, Enum):
    """Foot traffic level options"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class BinPredictionRequest(BaseModel):
    """Request schema for waste bin fill prediction"""
    bin_id: str = Field(..., description="Unique identifier for the bin")
    current_fill_level_percent: float = Field(..., ge=0, le=100, description="Current fill level percentage")
    dustbin_capacity_liters: float = Field(..., gt=0, description="Bin capacity in liters")
    fill_rate_per_hour: float = Field(..., ge=0, description="Fill rate per hour")
    day_of_week: Optional[str] = Field(None, description="Day of the week (auto-filled if not provided)")
    hour: Optional[int] = Field(None, ge=0, le=23, description="Hour of the day (auto-filled if not provided)")
    month: Optional[int] = Field(None, ge=1, le=12, description="Month (auto-filled if not provided)")
    is_weekend: Optional[int] = Field(None, ge=0, le=1, description="Is weekend flag (auto-filled if not provided)")
    is_holiday: int = Field(0, ge=0, le=1, description="Is holiday flag")
    temperature_c: float = Field(30, description="Temperature in Celsius")
    precipitation_mm: float = Field(0, ge=0, description="Precipitation in millimeters")
    foot_traffic_level: FootTrafficLevel = Field(FootTrafficLevel.MEDIUM, description="Foot traffic level")

class BinPredictionResponse(BaseModel):
    """Response schema for waste bin fill prediction"""
    bin_id: str
    current_fill_level_percent: float
    time_to_full_hours: float = Field(..., description="Predicted time until bin is full (hours)")
    status: str = Field(..., description="Bin status: Safe, Nearly Full, or Overflowing")
    predicted_at: datetime

    class Config:
        from_attributes = True