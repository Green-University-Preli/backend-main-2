"""
SQLAlchemy models for E-Waste Price Estimator
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from .database import Base

class Device(Base):
    """
    Device model - stores device specifications and details
    """
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_type = Column(String(50), nullable=False)  # Laptop, Smartphone, etc.
    brand = Column(String(100), nullable=False)       # Dell, Apple, etc.
    model = Column(String(200), nullable=False)       # XPS 13, iPhone 12, etc.
    year = Column(Integer, nullable=False)
    weight_kg = Column(Float, nullable=False)
    screen_size_inches = Column(Float, nullable=False)
    battery_capacity_wh = Column(Float, nullable=False)
    original_msrp_usd = Column(Float, nullable=False)
    gold_content_g = Column(Float, nullable=False)
    silver_content_g = Column(Float, nullable=False)
    copper_content_g = Column(Float, nullable=False)
    palladium_content_g = Column(Float, nullable=False)
    location_state = Column(String(10), nullable=False)  # TX, CA, etc.
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Device(brand='{self.brand}', model='{self.model}', type='{self.device_type}')>"

class MetalPrice(Base):
    """
    Metal prices model - stores current precious metal prices
    """
    __tablename__ = "metal_prices"

    id = Column(Integer, primary_key=True, index=True)
    gold_price_usd_per_g = Column(Float, nullable=False)
    silver_price_usd_per_g = Column(Float, nullable=False)
    copper_price_usd_per_g = Column(Float, nullable=False)
    palladium_price_usd_per_g = Column(Float, nullable=False)
    
    # Metadata
    effective_date = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Integer, default=1)  # 1 for active, 0 for inactive
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<MetalPrice(gold={self.gold_price_usd_per_g}, effective_date='{self.effective_date}')>"

class PredictionLog(Base):
    """
    Prediction log model - stores prediction history
    """
    __tablename__ = "prediction_logs"

    id = Column(Integer, primary_key=True, index=True)
    device_type = Column(String(50), nullable=False)
    brand = Column(String(100), nullable=False)
    model = Column(String(200), nullable=False)
    year = Column(Integer, nullable=False)
    age_years = Column(Integer, nullable=False)
    condition = Column(String(50), nullable=False)  # Good, Fair, Poor, etc.
    predicted_price = Column(Float, nullable=False)
    
    # Input data snapshot (for debugging/analysis)
    input_data = Column(Text)  # JSON string of complete input data
    
    # Metadata
    predicted_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<PredictionLog(brand='{self.brand}', model='{self.model}', price=${self.predicted_price})>"