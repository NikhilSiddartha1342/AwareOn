"""
Train fatigue prediction model using synthetic data.
Run: python scripts/train_model.py
"""

import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

np.random.seed(42)

def generate_synthetic_data(n_samples=5000):
    """Generate synthetic training data."""
    # Alert state (not fatigued)
    n_alert = n_samples // 2
    alert_ear = np.random.normal(0.30, 0.04, n_alert)
    alert_mar = np.random.normal(0.2, 0.1, n_alert)
    alert_perclos = np.random.normal(0.05, 0.03, n_alert)
    alert_blink = np.random.normal(15, 4, n_alert)
    alert_yawn = np.random.poisson(0.5, n_alert)

    # Fatigued state
    n_fatigued = n_samples - n_alert
    fatigue_ear = np.random.normal(0.18, 0.04, n_fatigued)
    fatigue_mar = np.random.normal(0.65, 0.15, n_fatigued)
    fatigue_perclos = np.random.normal(0.45, 0.15, n_fatigued)
    fatigue_blink = np.random.normal(8, 5, n_fatigued)
    fatigue_yawn = np.random.poisson(4, n_fatigued)

    X_alert = np.column_stack([alert_ear, alert_mar, alert_perclos, alert_blink, alert_yawn])
    X_fatigue = np.column_stack([fatigue_ear, fatigue_mar, fatigue_perclos, fatigue_blink, fatigue_yawn])

    X = np.vstack([X_alert, X_fatigue])
    y = np.array([0] * n_alert + [1] * n_fatigued)

    # Clip to valid ranges
    X[:, 0] = np.clip(X[:, 0], 0.05, 0.5)
    X[:, 1] = np.clip(X[:, 1], 0.0, 1.5)
    X[:, 2] = np.clip(X[:, 2], 0.0, 1.0)
    X[:, 3] = np.clip(X[:, 3], 0.0, 50.0)
    X[:, 4] = np.clip(X[:, 4], 0, 20)

    return X, y


def main():
    os.makedirs("models", exist_ok=True)

    print("Generating synthetic training data...")
    X, y = generate_synthetic_data(10000)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    print("Training RandomForest model...")
    model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=["Alert", "Fatigued"]))

    # Feature importances
    features = ["EAR", "MAR", "PERCLOS", "Blink Rate", "Yawn Freq"]
    importances = model.feature_importances_
    print("\nFeature Importances:")
    for name, imp in sorted(zip(features, importances), key=lambda x: -x[1]):
        print(f"  {name}: {imp:.4f}")

    joblib.dump(model, "models/fatigue_model.pkl")
    joblib.dump(scaler, "models/scaler.pkl")
    print("\nModel saved to models/fatigue_model.pkl")
    print("Scaler saved to models/scaler.pkl")


if __name__ == "__main__":
    main()
