"""
Waste Bin Fill Level Predictor - ML Model Wrapper
"""
import joblib
import pandas as pd
import numpy as np
import os
from typing import Dict, Any, Optional
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WasteBinPredictor:
    """
    Waste bin fill level predictor that loads ML models for prediction
    """

    def __init__(self, model_dir: str = 'bin-models'):
        """
        Initialize the predictor and load the models

        Args:
            model_dir (str): Directory containing the ML model files
        """
        self.model = None
        self.label_encoders = None
        self.scaler = None
        self.model_dir = model_dir
        self.is_loaded = False
        
        # Load models on initialization
        self.load_models()

    def load_models(self):
        """Load the ML models once"""
        try:
            logger.info(f"🔄 Loading bin prediction models from: {self.model_dir}")
            
            # Check if directory exists
            if not os.path.exists(self.model_dir):
                logger.error(f"❌ Model directory '{self.model_dir}' not found.")
                self.is_loaded = False
                return
            
            # Load individual model files
            model_path = os.path.join(self.model_dir, "waste_fill_predictor.pkl")
            encoders_path = os.path.join(self.model_dir, "label_encoders.pkl")
            scaler_path = os.path.join(self.model_dir, "scaler.pkl")
            
            # Check if all files exist
            for path, name in [(model_path, "predictor"), (encoders_path, "encoders"), (scaler_path, "scaler")]:
                if not os.path.exists(path):
                    logger.error(f"❌ {name} file not found: {path}")
                    self.is_loaded = False
                    return
            
            # Load the models
            self.model = joblib.load(model_path)
            self.label_encoders = joblib.load(encoders_path)
            self.scaler = joblib.load(scaler_path)
            
            self.is_loaded = True
            logger.info("✅ Bin prediction models loaded successfully!")
            logger.info(f"📊 Available encoders: {list(self.label_encoders.keys())}")

        except Exception as e:
            logger.error(f"❌ Error loading bin prediction models: {str(e)}")
            self.is_loaded = False

    def get_status(self, fill_percent: float, predicted_time: float) -> str:
        """
        Determine bin status based on fill level and predicted time

        Args:
            fill_percent (float): Current fill percentage
            predicted_time (float): Predicted time to full (hours)

        Returns:
            str: Status of the bin
        """
        if predicted_time < 2:
            return "Overflowing"
        elif fill_percent >= 90:
            return "Overflowing"
        elif fill_percent >= 70:
            return "Nearly Full"
        else:
            return "Safe"

    def predict_fill_time(self, bin_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict time until bin is full

        Args:
            bin_data (dict): Dictionary containing bin information

        Returns:
            dict: Prediction results

        Raises:
            ValueError: If models are not loaded or prediction fails
        """
        if not self.is_loaded:
            raise ValueError("Models not loaded. Please check model files.")

        try:
            # Fill missing features with current datetime
            now = datetime.now()
            
            if bin_data.get('day_of_week') is None:
                bin_data['day_of_week'] = now.strftime("%A")
            if bin_data.get('hour') is None:
                bin_data['hour'] = now.hour
            if bin_data.get('month') is None:
                bin_data['month'] = now.month
            if bin_data.get('is_weekend') is None:
                bin_data['is_weekend'] = int(now.weekday() >= 5)

            # Convert to DataFrame
            df = pd.DataFrame([bin_data])
            
            # Keep bin_id for response
            bin_id = df['bin_id'].iloc[0]
            current_fill = df['current_fill_level_percent'].iloc[0]
            
            # Drop bin_id for prediction
            df_features = df.drop(columns=["bin_id"])

            # Encode categorical features
            if 'day_of_week' in self.label_encoders:
                df_features["day_of_week"] = self.label_encoders["day_of_week"].transform(df_features["day_of_week"])
            
            if 'foot_traffic_level' in self.label_encoders:
                df_features["foot_traffic_level"] = self.label_encoders["foot_traffic_level"].transform(df_features["foot_traffic_level"])

            # Scale numeric features
            numeric_cols = [
                "hour", "month", "temperature_c", "precipitation_mm",
                "dustbin_capacity_liters", "fill_rate_per_hour", 
                "current_fill_level_percent"
            ]
            
            # Only scale columns that exist
            available_numeric_cols = [col for col in numeric_cols if col in df_features.columns]
            df_features[available_numeric_cols] = self.scaler.transform(df_features[available_numeric_cols])

            # Enforce exact feature order (from original model training)
            feature_order = [
                "day_of_week",
                "hour", 
                "month",
                "is_weekend",
                "is_holiday",
                "temperature_c",
                "precipitation_mm",
                "foot_traffic_level",
                "dustbin_capacity_liters",
                "fill_rate_per_hour",
                "current_fill_level_percent"
            ]
            
            # Reorder columns to match training order
            available_features = [col for col in feature_order if col in df_features.columns]
            df_features = df_features[available_features]

            # Make prediction
            predicted_time = self.model.predict(df_features)[0]
            status = self.get_status(current_fill, predicted_time)

            return {
                "bin_id": bin_id,
                "current_fill_level_percent": current_fill,
                "time_to_full_hours": round(float(predicted_time), 2),
                "status": status,
                "predicted_at": datetime.now()
            }

        except Exception as e:
            logger.error(f"Error during bin prediction: {str(e)}")
            raise ValueError(f"Prediction failed: {str(e)}")

    def get_model_status(self) -> Dict[str, Any]:
        """Get model status information"""
        return {
            "is_loaded": self.is_loaded,
            "model_dir": self.model_dir,
            "available_encoders": list(self.label_encoders.keys()) if self.label_encoders else [],
            "loaded_at": datetime.now().isoformat() if self.is_loaded else None
        }

# Global predictor instance
bin_predictor: Optional[WasteBinPredictor] = None

def get_bin_predictor() -> WasteBinPredictor:
    """Get the global bin predictor instance"""
    global bin_predictor
    if bin_predictor is None:
        bin_predictor = WasteBinPredictor()
    return bin_predictor