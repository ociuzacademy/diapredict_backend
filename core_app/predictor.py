"""
Diabetes Prediction Service using XGBoost Model

This module provides a singleton predictor service that loads and uses
the pre-trained XGBoost diabetes prediction model.
"""
import os
import pickle
import pandas as pd
import numpy as np
import xgboost as xgb
from django.conf import settings


class DiabetesPredictor:
    """
    Singleton class for diabetes prediction using XGBoost model.
    
    Loads the pre-trained model and encoders from the ml_model directory
    and provides prediction functionality.
    """
    
    _instance = None
    _model = None
    _gender_encoder = None
    _smoking_encoder = None
    _is_loaded = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._is_loaded:
            self._load_model()
    
    def _load_model(self):
        """Load the XGBoost model and encoders from pickle files."""
        # Construct path to model files
        base_dir = settings.BASE_DIR
        model_dir = os.path.join(base_dir, 'ml_model', 'diapredictxboost')

        # Try to load pickled model first (legacy)
        model_path = os.path.join(model_dir, 'diabetes_model.pkl')
        try:
            with open(model_path, 'rb') as f:
                self._model = pickle.load(f)
            print("✓ Diabetes prediction model loaded from pickle")
        except FileNotFoundError:
            # Missing files: propagate as runtime error
            raise RuntimeError(f"Model files not found in {model_dir}")
        except Exception as e_pickle:
            # If pickle-based loading fails (common when numpy versions differ),
            # attempt to load XGBoost native model file (.json) as a fallback.
            try:
                xgb_path = os.path.join(model_dir, 'diabetes_model.json')
                if os.path.exists(xgb_path):
                    model = xgb.XGBClassifier()
                    model.load_model(xgb_path)
                    self._model = model
                    print("✓ Diabetes prediction model loaded from XGBoost native file")
                else:
                    # Re-raise the original pickle error if no fallback is available
                    print(f"✗ Error loading pickled model: {e_pickle}")
                    raise RuntimeError(f"Failed to load model: {e_pickle}")
            except Exception as e_native:
                print(f"✗ Error loading model (pickle fallback + native fallback failed): {e_native}")
                raise RuntimeError(f"Failed to load model: {e_native}")

        # Load encoders (encoders are still pickled)
        try:
            gender_encoder_path = os.path.join(model_dir, 'gender_encoder.pkl')
            with open(gender_encoder_path, 'rb') as f:
                self._gender_encoder = pickle.load(f)

            smoking_encoder_path = os.path.join(model_dir, 'smoking_encoder.pkl')
            with open(smoking_encoder_path, 'rb') as f:
                self._smoking_encoder = pickle.load(f)
        except Exception as e_enc:
            print(f"✗ Error loading encoders: {e_enc}")
            raise RuntimeError(f"Failed to load encoders: {e_enc}")

        self._is_loaded = True
    
    def get_gender_options(self):
        """Return available gender options from the encoder."""
        if self._gender_encoder:
            return list(self._gender_encoder.classes_)
        return ['Female', 'Male', 'Other']
    
    def get_smoking_options(self):
        """Return available smoking history options from the encoder."""
        if self._smoking_encoder:
            return list(self._smoking_encoder.classes_)
        return ['never', 'former', 'current', 'ever', 'not current', 'No Info']
    
    def predict(self, gender: str, age: float, hypertension: int, heart_disease: int,
                smoking_history: str, bmi: float, hba1c_level: float, 
                blood_glucose_level: float) -> dict:
        """
        Make a diabetes prediction based on input health parameters.
        
        Args:
            gender: Gender (Male/Female/Other)
            age: Age in years
            hypertension: 0 or 1 indicating hypertension status
            heart_disease: 0 or 1 indicating heart disease status
            smoking_history: Smoking history category
            bmi: Body Mass Index
            hba1c_level: HbA1c level
            blood_glucose_level: Blood glucose level
        
        Returns:
            dict with prediction result, probability, and risk level
        """
        if not self._is_loaded:
            raise RuntimeError("Model not loaded. Cannot make predictions.")
        
        try:
            # Encode categorical features
            gender_encoded = self._encode_gender(gender)
            smoking_encoded = self._encode_smoking(smoking_history)
            
            # Create input dataframe with correct column order
            input_data = pd.DataFrame({
                'gender': [gender_encoded],
                'age': [float(age)],
                'hypertension': [int(hypertension)],
                'heart_disease': [int(heart_disease)],
                'smoking_history': [smoking_encoded],
                'bmi': [float(bmi)],
                'HbA1c_level': [float(hba1c_level)],
                'blood_glucose_level': [float(blood_glucose_level)]
            })
            
            # Make prediction
            prediction = self._model.predict(input_data)[0]
            probability = self._model.predict_proba(input_data)[0][1]
            
            # Determine risk level
            if probability < 0.3:
                risk_level = 'LOW'
            elif probability < 0.6:
                risk_level = 'MEDIUM'
            else:
                risk_level = 'HIGH'
            
            return {
                'prediction_result': bool(prediction == 1),
                'probability': float(probability),
                'risk_level': risk_level,
                'prediction_label': 'Diabetic' if prediction == 1 else 'Non-Diabetic'
            }
            
        except Exception as e:
            raise RuntimeError(f"Prediction failed: {e}")
    
    def _encode_gender(self, gender: str) -> int:
        """Encode gender string to numeric value."""
        try:
            # Handle case-insensitive matching
            gender_classes = {g.lower(): g for g in self._gender_encoder.classes_}
            matched_gender = gender_classes.get(gender.lower(), gender)
            return int(self._gender_encoder.transform([matched_gender])[0])
        except Exception:
            # Default to 0 if encoding fails
            return 0
    
    def _encode_smoking(self, smoking_history: str) -> int:
        """Encode smoking history string to numeric value."""
        try:
            # Handle case-insensitive matching
            smoking_classes = {s.lower(): s for s in self._smoking_encoder.classes_}
            matched_smoking = smoking_classes.get(smoking_history.lower(), smoking_history)
            return int(self._smoking_encoder.transform([matched_smoking])[0])
        except Exception:
            # Default to 0 if encoding fails
            return 0


# Singleton instance
def get_predictor() -> DiabetesPredictor:
    """Get the singleton DiabetesPredictor instance."""
    return DiabetesPredictor()
