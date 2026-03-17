"""
reporter.py
Generates anomaly reports and visualizations.
"""

import pandas as pd
import json
import os
from datetime import datetime


def save_report(results: pd.DataFrame, output_dir: str = "reports") -> str:
    """Save anomalies to JSON and CSV reports."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    anomalies = results[results["anomaly"] == True].copy()
    anomalies["timestamp"] = anomalies["timestamp"].astype(str)

    # JSON
    json_path = os.path.join(output_dir, f"anomalies_{timestamp}.json")
    anomalies.to_json(json_path, orient="records", indent=2)

    # CSV
    csv_path = os.path.join(output_dir, f"anomalies_{timestamp}.csv")
    anomalies.to_csv(csv_path, index=False)

    return json_path, csv_path


def print_summary(results: pd.DataFrame):
    """Print a console summary of detected anomalies."""
    total     = len(results)
    anomalies = results[results["anomaly"] == True]
    n_anom    = len(anomalies)

    print(f"\n{'═'*65}")
    print(f"  ANOMALY DETECTION SUMMARY")
    print(f"{'═'*65}")
    print(f"  Total records analyzed : {total}")
    print(f"  Anomalies detected     : {n_anom} ({n_anom/total*100:.1f}%)")
    print(f"{'═'*65}")

    if n_anom > 0:
        top = anomalies.nlargest(5, "risk_score")[
            ["timestamp", "src_ip", "dst_ip", "dst_port",
             "bytes_sent", "risk_score"]
        ]
        print("\n  TOP 5 HIGHEST RISK ANOMALIES:")
        print(f"  {'TIMESTAMP':<22} {'SRC IP':<16} {'DST IP':<14} "
              f"{'PORT':<6} {'BYTES SENT':<12} RISK")
        print(f"  {'─'*60}")
        for _, row in top.iterrows():
            print(f"  {str(row['timestamp']):<22} {row['src_ip']:<16} "
                  f"{row['dst_ip']:<14} {int(row['dst_port']):<6} "
                  f"{int(row['bytes_sent']):<12} {row['risk_score']:.1f}/100")
    print()


def plot_anomalies(results: pd.DataFrame, output_dir: str = "reports"):
    """Generate a matplotlib chart of traffic with anomalies highlighted."""
    try:
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates

        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        fig, axes = plt.subplots(2, 1, figsize=(14, 8))
        fig.suptitle("Network Anomaly Detection Results", fontsize=14, fontweight="bold")

        normal    = results[results["anomaly"] == False]
        anomalies = results[results["anomaly"] == True]

        # Plot 1: Bytes sent over time
        ax1 = axes[0]
        ax1.plot(normal["timestamp"],    normal["bytes_sent"],
                 "b.", alpha=0.4, markersize=3, label="Normal")
        ax1.plot(anomalies["timestamp"], anomalies["bytes_sent"],
                 "r^", alpha=0.9, markersize=6, label="Anomaly")
        ax1.set_ylabel("Bytes Sent")
        ax1.set_title("Bytes Sent Over Time")
        ax1.legend()
        ax1.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d %H:%M"))
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=30)

        # Plot 2: Risk score over time
        ax2 = axes[1]
        sc = ax2.scatter(results["timestamp"], results["risk_score"],
                         c=results["risk_score"], cmap="RdYlGn_r",
                         alpha=0.6, s=10)
        plt.colorbar(sc, ax=ax2, label="Risk Score")
        ax2.set_ylabel("Risk Score (0-100)")
        ax2.set_title("Risk Score Over Time")
        ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m/%d %H:%M"))
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=30)

        plt.tight_layout()
        chart_path = os.path.join(output_dir, f"anomaly_chart_{timestamp}.png")
        plt.savefig(chart_path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"[+] Chart saved: {chart_path}")
        return chart_path

    except ImportError:
        print("[WARNING] matplotlib not installed — skipping chart generation.")
        return None
