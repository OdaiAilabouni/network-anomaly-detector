#!/usr/bin/env python3
"""
detector_cli.py — Network Anomaly Detector CLI
===============================================
Usage:
    python detector_cli.py --generate-sample
    python detector_cli.py --train data/sample_logs.csv
    python detector_cli.py --detect data/sample_logs.csv
    python detector_cli.py --detect data/sample_logs.csv --plot

Author : Odai Ailabouni
GitHub : https://github.com/OdaiAilabouni/network-anomaly-detector
"""

import argparse
import sys
import os

from modules.data_loader import load_logs, preprocess, generate_sample_logs
from modules.detector    import train, load_model, predict, build_results
from modules.reporter    import save_report, print_summary, plot_anomalies


def banner():
    print("""
╔══════════════════════════════════════════════════════╗
║       NETWORK ANOMALY DETECTOR  v1.0                ║
║       Author : Odai Ailabouni                       ║
║       Model  : Isolation Forest (scikit-learn)      ║
╚══════════════════════════════════════════════════════╝
""")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Network Anomaly Detector — by Odai Ailabouni"
    )
    parser.add_argument("--generate-sample", action="store_true",
                        help="Generate synthetic sample logs for testing")
    parser.add_argument("--train",  metavar="CSV",
                        help="Train the model on a network log CSV file")
    parser.add_argument("--detect", metavar="CSV",
                        help="Detect anomalies in a network log CSV file")
    parser.add_argument("--contamination", type=float, default=0.05,
                        help="Expected anomaly fraction (default: 0.05 = 5%%)")
    parser.add_argument("--plot",   action="store_true",
                        help="Generate anomaly chart (requires matplotlib)")
    parser.add_argument("--out",    default="reports",
                        help="Output directory for reports (default: ./reports)")
    return parser.parse_args()


def main():
    banner()
    args = parse_args()

    if args.generate_sample:
        os.makedirs("data", exist_ok=True)
        generate_sample_logs(n=500, output_path="data/sample_logs.csv")
        print("[*] Run: python detector_cli.py --train data/sample_logs.csv")
        return

    if args.train:
        if not os.path.isfile(args.train):
            print(f"[ERROR] File not found: {args.train}")
            sys.exit(1)
        print(f"[*] Loading logs: {args.train}")
        df       = load_logs(args.train)
        features = preprocess(df)
        print(f"[*] Training Isolation Forest on {len(df)} records "
              f"(contamination={args.contamination})...")
        train(features, contamination=args.contamination)
        print("[+] Training complete. Run --detect to analyze logs.")
        return

    if args.detect:
        if not os.path.isfile(args.detect):
            print(f"[ERROR] File not found: {args.detect}")
            sys.exit(1)

        model_exists = os.path.isfile("models/isolation_forest.pkl")
        print(f"[*] Loading logs: {args.detect}")
        df       = load_logs(args.detect)
        features = preprocess(df)

        if model_exists:
            print("[*] Loading trained model...")
            model, scaler = load_model()
            predictions, scores = predict(features, model, scaler)
        else:
            print("[*] No trained model found — training on current data...")
            _, _, predictions, scores = train(
                features, contamination=args.contamination
            )

        results = build_results(df, predictions, scores)
        print_summary(results)

        json_path, csv_path = save_report(results, args.out)
        print(f"[+] JSON report: {json_path}")
        print(f"[+] CSV  report: {csv_path}")

        if args.plot:
            plot_anomalies(results, args.out)
        return

    print("[ERROR] No action specified. Use --help for usage.")
    sys.exit(1)


if __name__ == "__main__":
    main()
