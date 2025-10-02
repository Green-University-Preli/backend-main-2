# E-Waste Price Estimator API

FastAPI-based API for estimating e-waste prices using machine learning.

## Features

- 🤖 **E-waste Price Prediction**: ML-powered price estimation using `enhanced_ewaste_nn_model.pkl`
- �️ **Waste Bin Fill Prediction**: Smart bin monitoring with fill-time predictions
- �🗄️ **PostgreSQL Database Integration**: Device specs and historical data
- 📱 **Device Specification Management**: Complete CRUD operations
- 💰 **Metal Price Tracking**: Real-time precious metal prices
- 📊 **Prediction Logging**: Full audit trail of all predictions
- 🔄 **RESTful API**: Auto-generated documentation with Swagger/ReDoc

## Quick Start

### 1. Prerequisites

- Python 3.8+
- PostgreSQL 12+
- User: `javafest`, Password: `12`

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Database

```bash
python init_db.py
```

### 4. Place Model File

Make sure `enhanced_ewaste_nn_model.pkl` is in the project root directory.

### 5. Run the API

```bash
uvicorn main:app --reload
```

The API will be available at: http://localhost:8000

## API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Core Endpoints

**E-waste Price Prediction:**
- `POST /api/v1/predict/price` - Predict e-waste price
- `GET /api/v1/predict/model/status` - Get ML model status
- `POST /api/v1/predict/model/reload` - Reload ML model

**Waste Bin Fill Prediction:**
- `POST /api/v1/bins/predict` - Predict bin fill time
- `GET /api/v1/bins/model/status` - Get bin model status
- `POST /api/v1/bins/model/reload` - Reload bin models
- `GET /api/v1/bins/predict/demo` - Demo bin prediction

### Device Management

- `POST /api/v1/devices/` - Add new device
- `GET /api/v1/devices/` - List devices (with pagination)
- `GET /api/v1/devices/search` - Search devices
- `GET /api/v1/devices/{id}` - Get specific device
- `PUT /api/v1/devices/{id}` - Update device
- `DELETE /api/v1/devices/{id}` - Delete device

### Metal Prices

- `POST /api/v1/prices/` - Update metal prices
- `GET /api/v1/prices/current` - Get current prices
- `GET /api/v1/prices/history` - Get price history

### Health Check

- `GET /health` - System health status

## Usage Example

### 1. Price Prediction

```bash
curl -X POST "http://localhost:8000/api/v1/predict/price" \
  -H "Content-Type: application/json" \
  -d '{
    "device_type": "Laptop",
    "brand": "Dell",
    "model": "XPS 13",
    "year": 2018,
    "age_years": 7,
    "condition": "Fair"
  }'
```

### 2. Add Device

```bash
curl -X POST "http://localhost:8000/api/v1/devices/" \
  -H "Content-Type: application/json" \
  -d '{
    "device_type": "Laptop",
    "brand": "Lenovo",
    "model": "ThinkPad X1",
    "year": 2020,
    "weight_kg": 1.15,
    "screen_size_inches": 14.0,
    "battery_capacity_wh": 57.0,
    "original_msrp_usd": 1599,
    "gold_content_g": 0.178,
    "silver_content_g": 2.1,
    "copper_content_g": 95.2,
    "palladium_content_g": 0.052,
    "location_state": "NY"
  }'
```

### 3. Update Metal Prices

```bash
curl -X POST "http://localhost:8000/api/v1/prices/" \
  -H "Content-Type: application/json" \
  -d '{
    "gold_price_usd_per_g": 66.5,
    "silver_price_usd_per_g": 0.87,
    "copper_price_usd_per_g": 0.0096,
    "palladium_price_usd_per_g": 74.2
  }'
```

### 4. Predict Bin Fill Time

```bash
curl -X POST "http://localhost:8000/api/v1/bins/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "bin_id": "BIN_001",
    "current_fill_level_percent": 65.0,
    "dustbin_capacity_liters": 120.0,
    "fill_rate_per_hour": 5.2,
    "temperature_c": 25.0,
    "precipitation_mm": 0.0,
    "foot_traffic_level": "Medium",
    "is_holiday": 0
  }'
```

**Response:**
```json
{
  "bin_id": "BIN_001",
  "current_fill_level_percent": 65.0,
  "time_to_full_hours": 6.75,
  "status": "Safe",
  "predicted_at": "2025-09-25T10:30:00"
}
```

## Database Schema

### Tables

1. **devices** - Device specifications
2. **metal_prices** - Historical metal prices
3. **prediction_logs** - Prediction history

### Key Relationships

- Predictions link user input with device specs and current metal prices
- Metal prices maintain history with active/inactive status
- All predictions are logged for analysis

## Architecture

```
User Input (6 fields) 
    ↓
API finds device specs in DB
    ↓ 
API gets current metal prices
    ↓
Combines into 19 fields for ML model
    ↓
ML model predicts price
    ↓
Result logged and returned
```

## Environment Variables

Create `.env` file from `.env.example`:

```env
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=ewaste_db
DATABASE_USER=javafest
DATABASE_PASSWORD=12
MODEL_PATH=enhanced_ewaste_nn_model.pkl
API_HOST=0.0.0.0
API_PORT=8000
```

## Error Handling

- Device not found: Returns 404 with helpful message
- Metal prices missing: Returns 404 with update instruction
- Model errors: Returns 400 with error details
- Database errors: Returns 500 with error message

## Logging

All predictions and errors are logged for monitoring and debugging.

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black .
flake8 .
```

## Production Deployment

1. Set environment variables appropriately
2. Use a production WSGI server (gunicorn)
3. Configure proper CORS origins
4. Set up database backups
5. Monitor logs and health endpoint

## Support

For issues or questions, check the API documentation at `/docs` or review the logs.