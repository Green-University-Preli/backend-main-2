"""
Database configuration and connection for E-Waste Price Estimator
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database configuration
DATABASE_URL = "postgresql://postgres:12345@localhost/zerobin"

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class
Base = declarative_base()

def get_db():
    """
    Dependency to get database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_database():
    """
    Create database if it doesn't exist
    """
    try:
        # Create database if it doesn't exist
        engine_temp = create_engine("postgresql://javafest:12@localhost/postgres")
        with engine_temp.connect() as conn:
            conn.execute(text("COMMIT"))
            conn.execute(text("CREATE DATABASE ewaste_db"))
    except Exception as e:
        print(f"Database might already exist or error: {e}")

def init_db():
    """
    Initialize database tables
    """
    # Import all models here to ensure they are registered
    from .models import Device, MetalPrice
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")