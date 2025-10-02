#!/usr/bin/env python3
"""
Test script for merged FastAPI application
Tests both E-waste price prediction and bin fill prediction
"""
import sys
import os
import requests
import json

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health Check: {data['status']}")
            print(f"   Database: {'✅' if data['database_connected'] else '❌'}")
            print(f"   ML Models: {'✅' if data['model_loaded'] else '❌'}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")

def test_ewaste_prediction():
    """Test e-waste price prediction"""
    print("\n💰 Testing E-waste Price Prediction...")
    
    # First, add metal prices
    metal_prices = {
        "gold_price_usd_per_g": 65.0,
        "silver_price_usd_per_g": 0.85,
        "copper_price_usd_per_g": 0.0094,
        "palladium_price_usd_per_g": 72.0
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/prices/", json=metal_prices)
        if response.status_code == 200:
            print("✅ Metal prices updated")
        else:
            print(f"⚠️ Metal prices update failed: {response.status_code}")
    except Exception as e:
        print(f"⚠️ Metal prices error: {e}")
    
    # Test prediction
    prediction_data = {
        "device_type": "Laptop",
        "brand": "Dell",
        "model": "XPS 13",
        "year": 2018,
        "age_years": 7,
        "condition": "Fair"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/predict/price", json=prediction_data)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ E-waste prediction: ${data['estimated_price']}")
            print(f"   Device: {data['brand']} {data['model']} ({data['year']})")
            print(f"   Condition: {data['condition']}")
        else:
            print(f"❌ E-waste prediction failed: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ E-waste prediction error: {e}")

def test_bin_prediction():
    """Test waste bin fill prediction"""
    print("\n🗑️ Testing Bin Fill Prediction...")
    
    bin_data = {
        "bin_id": "BIN_TEST_001",
        "current_fill_level_percent": 65.0,
        "dustbin_capacity_liters": 120.0,
        "fill_rate_per_hour": 5.2,
        "temperature_c": 25.0,
        "precipitation_mm": 0.0,
        "foot_traffic_level": "Medium",
        "is_holiday": 0
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/v1/bins/predict", json=bin_data)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Bin prediction successful")
            print(f"   Bin ID: {data['bin_id']}")
            print(f"   Current Fill: {data['current_fill_level_percent']}%")
            print(f"   Time to Full: {data['time_to_full_hours']} hours")
            print(f"   Status: {data['status']}")
        else:
            print(f"❌ Bin prediction failed: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Bin prediction error: {e}")

def test_demo_endpoints():
    """Test demo endpoints"""
    print("\n🎯 Testing Demo Endpoints...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/bins/predict/demo")
        if response.status_code == 200:
            print("✅ Bin demo prediction successful")
        else:
            print(f"❌ Bin demo failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Bin demo error: {e}")

def main():
    """Run all tests"""
    print("🧪 Testing Merged FastAPI Application")
    print("=" * 50)
    
    test_health_check()
    test_ewaste_prediction()
    test_bin_prediction()
    test_demo_endpoints()
    
    print("\n" + "=" * 50)
    print("🎯 Test completed!")
    print("\n💡 API Documentation available at:")
    print(f"   Swagger UI: {BASE_URL}/docs")
    print(f"   ReDoc: {BASE_URL}/redoc")

if __name__ == "__main__":
    main()