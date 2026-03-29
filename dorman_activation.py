import csv
from datetime import datetime

INPUT_FILE = "processed/master_transactions7.csv"
OUTPUT_FILE = "flagged_dormant_wallets7.csv"

# Thresholds
DORMANT_SECONDS = 7 * 24 * 60 * 60      # 7 days
ACTIVATION_WINDOW = 60 * 60             # 1 hour
MIN_TX_COUNT = 3

wallet_activity = {}

# -------------------------------------------------
# Load transactions
# -------------------------------------------------
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        wallet = row["from_address"].lower()
        ts = int(row["timestamp"])

        if wallet not in wallet_activity:
            wallet_activity[wallet] = []

        wallet_activity[wallet].append(ts)

# -------------------------------------------------
# Detect dormant → sudden activation
# -------------------------------------------------
flagged_wallets = []

for wallet, timestamps in wallet_activity.items():
    if len(timestamps) < MIN_TX_COUNT:
        continue

    timestamps.sort()

    dormant_gap = timestamps[-MIN_TX_COUNT] - timestamps[0]
    activation_span = timestamps[-1] - timestamps[-MIN_TX_COUNT]

    if dormant_gap >= DORMANT_SECONDS and activation_span <= ACTIVATION_WINDOW:
        flagged_wallets.append({
            "wallet_address": wallet,
            "tx_count": len(timestamps),
            "dormant_seconds": dormant_gap,
            "activation_seconds": activation_span,
            "reason": "Dormant wallet suddenly activated"
        })

# -------------------------------------------------
# Write output
# -------------------------------------------------
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "wallet_address",
        "tx_count",
        "dormant_seconds",
        "activation_seconds",
        "reason"
    ])

    for w in flagged_wallets:
        writer.writerow([
            w["wallet_address"],
            w["tx_count"],
            w["dormant_seconds"],
            w["activation_seconds"],
            w["reason"]
        ])

print(f"Dormant activation heuristic complete. {len(flagged_wallets)} wallets flagged.")
