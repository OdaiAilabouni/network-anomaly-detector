"""
data_loader.py
Loads and preprocesses network log CSV files for anomaly detection.
"""

import pandas as pd
import numpy as np


REQUIRED_COLUMNS = ["timestamp", "src_ip", "dst_ip", "src_port", "dst_port",
                    "protocol", "bytes_sent", "bytes_recv", "duration", "packets"]


def load_logs(file_path: str) -> pd.DataFrame:
    """Load a network log CSV and validate columns."""
    df = pd.read_csv(file_path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in CSV: {missing}")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """Extract numeric features for ML model."""
    features = df[["bytes_sent", "bytes_recv", "duration", "packets",
                   "src_port", "dst_port"]].copy()

    # Add derived features
    features["bytes_total"]    = features["bytes_sent"] + features["bytes_recv"]
    features["bytes_ratio"]    = (features["bytes_sent"] /
                                  (features["bytes_recv"] + 1))
    features["packets_per_sec"] = (features["packets"] /
                                   (features["duration"] + 0.001))

    # Fill any NaN values
    features = features.fillna(0)
    return features


def generate_sample_logs(n: int = 500, output_path: str = "data/sample_logs.csv"):
    """Generate realistic synthetic network logs for demo/testing."""
    np.random.seed(42)
    timestamps = pd.date_range("2025-01-01", periods=n, freq="1min")

    data = {
        "timestamp":  timestamps,
        "src_ip":     [f"192.168.1.{np.random.randint(1,50)}" for _ in range(n)],
        "dst_ip":     [f"10.0.0.{np.random.randint(1,20)}" for _ in range(n)],
        "src_port":   np.random.randint(1024, 65535, n),
        "dst_port":   np.random.choice([80, 443, 22, 3389, 53, 8080], n),
        "protocol":   np.random.choice(["TCP", "UDP", "ICMP"], n, p=[0.7, 0.25, 0.05]),
        "bytes_sent": np.random.exponential(5000, n).astype(int),
        "bytes_recv": np.random.exponential(10000, n).astype(int),
        "duration":   np.random.exponential(2, n).round(3),
        "packets":    np.random.randint(1, 200, n),
    }

    # Inject anomalies (last 10 rows)
    for i in range(n - 10, n):
        data["bytes_sent"][i] = np.random.randint(500000, 2000000)  # data exfil spike
        data["packets"][i]    = np.random.randint(5000, 20000)       # port scan
        data["dst_port"][i]   = np.random.randint(1, 1024)           # privileged port

    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)
    print(f"[+] Sample logs generated: {output_path} ({n} records, 10 anomalies injected)")
    return df
