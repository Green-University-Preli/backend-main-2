"""
Database initialization script for E-Waste Price Estimator
"""
import sys
import os
from datetime import datetime

# Add the parent directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model.database import create_database, init_db, SessionLocal
from model.models import Device, MetalPrice

def populate_sample_data():
    """Populate database with sample devices and metal prices"""
    db = SessionLocal()
    
    try:
        print("📊 Adding sample data...")
        
        # Sample devices
        sample_devices = [
            {
                "device_type": "Laptop",
                "brand": "Dell",
                "model": "XPS 13",
                "year": 2018,
                "weight_kg": 1.23,
                "screen_size_inches": 13.3,
                "battery_capacity_wh": 52.0,
                "original_msrp_usd": 1299,
                "gold_content_g": 0.156,
                "silver_content_g": 1.89,
                "copper_content_g": 89.4,
                "palladium_content_g": 0.045,
                "location_state": "TX"
            },
            {
                "device_type": "Smartphone",
                "brand": "Apple",
                "model": "iPhone 12",
                "year": 2020,
                "weight_kg": 0.164,
                "screen_size_inches": 6.1,
                "battery_capacity_wh": 11.16,
                "original_msrp_usd": 799,
                "gold_content_g": 0.024,
                "silver_content_g": 0.189,
                "copper_content_g": 15.2,
                "palladium_content_g": 0.009,
                "location_state": "CA"
            },
            {
                "device_type": "Laptop",
                "brand": "HP",
                "model": "Pavilion 15",
                "year": 2019,
                "weight_kg": 1.85,
                "screen_size_inches": 15.6,
                "battery_capacity_wh": 41.0,
                "original_msrp_usd": 599,
                "gold_content_g": 0.089,
                "silver_content_g": 1.23,
                "copper_content_g": 67.8,
                "palladium_content_g": 0.032,
                "location_state": "NY"
            },
            {
                "device_type": "Smartphone",
                "brand": "Samsung",
                "model": "Galaxy S21",
                "year": 2021,
                "weight_kg": 0.171,
                "screen_size_inches": 6.2,
                "battery_capacity_wh": 15.48,
                "original_msrp_usd": 699,
                "gold_content_g": 0.028,
                "silver_content_g": 0.201,
                "copper_content_g": 18.4,
                "palladium_content_g": 0.011,
                "location_state": "FL"
            },
            {
                "device_type": "Tablet",
                "brand": "Apple",
                "model": "iPad Air",
                "year": 2020,
                "weight_kg": 0.458,
                "screen_size_inches": 10.9,
                "battery_capacity_wh": 28.6,
                "original_msrp_usd": 599,
                "gold_content_g": 0.067,
                "silver_content_g": 0.445,
                "copper_content_g": 34.2,
                "palladium_content_g": 0.019,
                "location_state": "WA"
            }
        ]
        
        for device_data in sample_devices:
            # Check if device already exists
            existing = db.query(Device).filter(
                Device.brand == device_data["brand"],
                Device.model == device_data["model"],
                Device.year == device_data["year"]
            ).first()
            
            if not existing:
                device = Device(**device_data)
                db.add(device)
                print(f"  ✅ Added: {device_data['brand']} {device_data['model']} ({device_data['year']})")
            else:
                print(f"  ⏭️  Skipped: {device_data['brand']} {device_data['model']} ({device_data['year']}) - already exists")
        
        # Current metal prices (approximate market prices)
        existing_prices = db.query(MetalPrice).filter(MetalPrice.is_active == 1).first()
        
        if not existing_prices:
            metal_prices = MetalPrice(
                gold_price_usd_per_g=65.0,
                silver_price_usd_per_g=0.85,
                copper_price_usd_per_g=0.0094,
                palladium_price_usd_per_g=72.0,
                is_active=1
            )
            db.add(metal_prices)
            print("  ✅ Added current metal prices")
        else:
            print("  ⏭️  Skipped: Metal prices already exist")
        
        db.commit()
        print("✅ Sample data added successfully!")
        
    except Exception as e:
        print(f"❌ Error adding sample data: {e}")
        db.rollback()
    finally:
        db.close()

def init_database():
    """Initialize the database with tables and sample data"""
    try:
        print("🔄 Initializing E-Waste Price Estimator Database...")
        
        # Create database if needed
        create_database()
        print("✅ Database created/verified")
        
        # Create tables
        init_db()
        print("✅ Tables created/verified")
        
        # Add sample data
        populate_sample_data()
        
        print("\n🎯 Database initialization complete!")
        print("\n📋 What's been set up:")
        print("  • PostgreSQL database 'ewaste_db'")
        print("  • Tables: devices, metal_prices, prediction_logs")
        print("  • Sample devices for testing")
        print("  • Current metal prices")
        
        print("\n🚀 Ready to start the FastAPI server!")
        print("   Run: uvicorn main:app --reload")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    init_database()