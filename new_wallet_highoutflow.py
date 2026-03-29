import csv
from collections import defaultdict

INPUT_FILE = "processed/master_transactions7.csv"
OUTPUT_FILE = "flagged_new_wallet_high_outflow7.csv"

# Thresholds
MAX_WALLET_AGE_SECONDS = 7 * 24 * 60 * 60   # 7 days
MIN_TOTAL_INFLOW = 0.01                     # ETH
OUTFLOW_RATIO_THRESHOLD = 0.7               # 70%

wallet_data = defaultdict(lambda: {
    "first_seen": None,
    "last_seen": None,
    "inflow": 0.0,
    "outflow": 0.0
})

# -------------------------------------------------
# Load transactions
# -------------------------------------------------
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        ts = int(row["timestamp"])
        from_addr = row["from_address"].lower()
        to_addr = row["to_address"].lower()
        value_eth = float(row["value_eth"])

        # Track sender
        wallet_data[from_addr]["last_seen"] = ts
        if wallet_data[from_addr]["first_seen"] is None:
            wallet_data[from_addr]["first_seen"] = ts
        wallet_data[from_addr]["outflow"] += value_eth

        # Track receiver
        wallet_data[to_addr]["last_seen"] = ts
        if wallet_data[to_addr]["first_seen"] is None:
            wallet_data[to_addr]["first_seen"] = ts
        wallet_data[to_addr]["inflow"] += value_eth

# -------------------------------------------------
# Detect new wallet + high outflow
# -------------------------------------------------
flagged_wallets = []

for wallet, data in wallet_data.items():
    if data["first_seen"] is None or data["last_seen"] is None:
        continue

    wallet_age = data["last_seen"] - data["first_seen"]

    if wallet_age > MAX_WALLET_AGE_SECONDS:
        continue

    if data["inflow"] < MIN_TOTAL_INFLOW:
        continue

    if data["inflow"] > 0:
        outflow_ratio = data["outflow"] / data["inflow"]
    else:
        continue

    if outflow_ratio >= OUTFLOW_RATIO_THRESHOLD:
        flagged_wallets.append({
            "wallet_address": wallet,
            "wallet_age_seconds": wallet_age,
            "total_inflow_eth": round(data["inflow"], 6),
            "total_outflow_eth": round(data["outflow"], 6),
            "outflow_ratio": round(outflow_ratio, 2),
            "reason": "New wallet with high outflow ratio"
        })

# -------------------------------------------------
# Write output
# -------------------------------------------------
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "wallet_address",
        "wallet_age_seconds",
        "total_inflow_eth",
        "total_outflow_eth",
        "outflow_ratio",
        "reason"
    ])

    for w in flagged_wallets:
        writer.writerow([
            w["wallet_address"],
            w["wallet_age_seconds"],
            w["total_inflow_eth"],
            w["total_outflow_eth"],
            w["outflow_ratio"],
            w["reason"]
        ])

print(f"New wallet high outflow heuristic complete. {len(flagged_wallets)} wallets flagged.")
