# Network Anomaly Detector

A machine learning tool that detects anomalous network traffic using an **Isolation Forest** model. Designed to help SOC analysts identify potential threats such as data exfiltration, port scans, and unusual traffic patterns.

Built as part of a cybersecurity portfolio by [Odai Ailabouni](https://github.com/OdaiAilabouni) — Cybersecurity Analyst | Security+, CCNA, CEH.

---

## Features

- **Isolation Forest ML Model** — Unsupervised anomaly detection, no labeled data needed
- **Feature Engineering** — Derives bytes ratio, packets per second, total bytes from raw logs
- **Risk Scoring** — Each record gets a 0–100 risk score
- **Top Anomalies Table** — Console summary of highest-risk traffic
- **JSON + CSV Reports** — Structured output ready for SIEM ingestion
- **Anomaly Visualization** — Matplotlib charts highlighting suspicious traffic over time
- **Sample Data Generator** — Built-in synthetic log generator for testing

---

## Project Structure

```
network-anomaly-detector/
├── detector_cli.py        # Main CLI entrypoint
├── modules/
│   ├── data_loader.py     # CSV loading, preprocessing, sample generation
│   ├── detector.py        # Isolation Forest training and prediction
│   └── reporter.py        # Reports, summary table, charts
├── data/                  # Input log files (gitignored)
├── models/                # Saved model files (gitignored)
├── reports/               # Output reports and charts (gitignored)
├── requirements.txt
└── README.md
```

---

## Setup

**1. Clone the repository:**
```bash
git clone https://github.com/OdaiAilabouni/network-anomaly-detector.git
cd network-anomaly-detector
```

**2. Install dependencies:**
```bash
pip install -r requirements.txt
```

---

## Usage

**Step 1 — Generate sample logs for testing:**
```bash
python detector_cli.py --generate-sample
```

**Step 2 — Train the model:**
```bash
python detector_cli.py --train data/sample_logs.csv
```

**Step 3 — Detect anomalies:**
```bash
python detector_cli.py --detect data/sample_logs.csv
```

**Step 4 — Detect with chart:**
```bash
python detector_cli.py --detect data/sample_logs.csv --plot
```

**Use your own log file:**
```bash
python detector_cli.py --train your_logs.csv --contamination 0.03
python detector_cli.py --detect your_logs.csv --plot
```

---

## Input CSV Format

Your network log CSV must include these columns:

| Column | Description |
|--------|-------------|
| timestamp | ISO datetime |
| src_ip | Source IP address |
| dst_ip | Destination IP address |
| src_port | Source port number |
| dst_port | Destination port number |
| protocol | TCP / UDP / ICMP |
| bytes_sent | Bytes sent in connection |
| bytes_recv | Bytes received |
| duration | Connection duration (seconds) |
| packets | Packet count |

---

## Sample Output

```
╔══════════════════════════════════════════════════════╗
║       NETWORK ANOMALY DETECTOR  v1.0                ║
║       Author : Odai Ailabouni                       ║
║       Model  : Isolation Forest (scikit-learn)      ║
╚══════════════════════════════════════════════════════╝

[*] Loading logs: data/sample_logs.csv
[*] Training Isolation Forest on 500 records (contamination=0.05)...
[+] Model saved to models/

═════════════════════════════════════════════════════════════════════
  ANOMALY DETECTION SUMMARY
═════════════════════════════════════════════════════════════════════
  Total records analyzed : 500
  Anomalies detected     : 25 (5.0%)

  TOP 5 HIGHEST RISK ANOMALIES:
  TIMESTAMP              SRC IP           DST IP         PORT   BYTES SENT   RISK
  ────────────────────────────────────────────────────────────
  2025-01-01 08:31:00    192.168.1.23     10.0.0.7       445    1842300      98.4/100
  2025-01-01 08:22:00    192.168.1.11     10.0.0.2       22     1654200      96.1/100
```

---

## How It Works

1. **Load** — Reads network log CSV into a pandas DataFrame
2. **Preprocess** — Extracts and engineers numeric features
3. **Train** — Fits an Isolation Forest (unsupervised, no labels needed)
4. **Score** — Each record gets an anomaly score and risk rating
5. **Report** — Saves JSON/CSV reports and optional matplotlib chart

---

## Author

**Odai Ailabouni** — Cybersecurity Analyst
Certifications: CompTIA Security+ | CCNA | CEH
GitHub: [github.com/OdaiAilabouni](https://github.com/OdaiAilabouni)
