"""ML-based fatigue prediction using RandomForest."""
import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler


class FatiguePredictor:
    """Predicts fatigue probability using a trained ML model."""

    FEATURE_NAMES = ["ear", "mar", "perclos", "blink_rate", "yawn_frequency"]

    def __init__(self, model_path="models/fatigue_model.pkl", scaler_path="models/scaler.pkl"):
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.model = None
        self.scaler = None
        self._load_model()

    def _load_model(self):
        """Load trained model and scaler if available."""
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            self.model = joblib.load(self.model_path)
            self.scaler = joblib.load(self.scaler_path)
            print("[FatiguePredictor] Model loaded successfully.")
        else:
            print("[FatiguePredictor] No trained model found. Using rule-based fallback.")
            self.model = None
            self.scaler = None

    def predict(self, ear, mar, perclos, blink_rate, yawn_frequency):
        """Predict fatigue probability (0.0 to 1.0)."""
        features = np.array([[ear, mar, perclos, blink_rate, yawn_frequency]])

        if self.model is not None and self.scaler is not None:
            features_scaled = self.scaler.transform(features)
            proba = self.model.predict_proba(features_scaled)
            fatigue_prob = proba[0][1] if proba.shape[1] > 1 else proba[0][0]
            return float(fatigue_prob)
        else:
            return self._rule_based_fallback(ear, mar, perclos, blink_rate, yawn_frequency)

    @staticmethod
    def _rule_based_fallback(ear, mar, perclos, blink_rate, yawn_frequency):
        """Simple rule-based fatigue scoring as fallback."""
        score = 0.0
        if ear < 0.21:
            score += 0.3
        if mar > 0.6:
            score += 0.2
        if perclos > 0.4:
            score += 0.3
        if blink_rate > 25 or blink_rate < 5:
            score += 0.1
        if yawn_frequency > 3:
            score += 0.1
        return min(score, 1.0)
