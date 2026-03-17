"""
detector.py
Trains an Isolation Forest model to detect network anomalies.
"""

import numpy as np
import pandas as pd
import joblib
import os
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


def train(features: pd.DataFrame, contamination: float = 0.05,
          model_dir: str = "models") -> tuple:
    """
    Train an Isolation Forest on network features.
    Returns (model, scaler, anomaly_scores).
    contamination = expected fraction of anomalies (default 5%).
    """
    scaler = StandardScaler()
    X = scaler.fit_transform(features)

    model = IsolationForest(
        n_estimators=200,
        contamination=contamination,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X)

    # -1 = anomaly, 1 = normal
    predictions = model.predict(X)
    scores      = model.decision_function(X)  # lower = more anomalous

    os.makedirs(model_dir, exist_ok=True)
    joblib.dump(model,  os.path.join(model_dir, "isolation_forest.pkl"))
    joblib.dump(scaler, os.path.join(model_dir, "scaler.pkl"))
    print(f"[+] Model saved to {model_dir}/")

    return model, scaler, predictions, scores


def load_model(model_dir: str = "models") -> tuple:
    """Load a previously trained model and scaler."""
    model  = joblib.load(os.path.join(model_dir, "isolation_forest.pkl"))
    scaler = joblib.load(os.path.join(model_dir, "scaler.pkl"))
    return model, scaler


def predict(features: pd.DataFrame, model, scaler) -> tuple:
    """Run predictions on new data using a loaded model."""
    X           = scaler.transform(features)
    predictions = model.predict(X)
    scores      = model.decision_function(X)
    return predictions, scores


def build_results(df: pd.DataFrame, predictions: np.ndarray,
                  scores: np.ndarray) -> pd.DataFrame:
    """Attach predictions and risk scores to the original DataFrame."""
    results = df.copy()
    results["anomaly"]    = predictions == -1
    results["risk_score"] = np.round((1 - (scores - scores.min()) /
                                      (scores.max() - scores.min() + 1e-9)) * 100, 2)
    return results
