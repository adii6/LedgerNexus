import csv
from collections import defaultdict

INPUT_FILE = "processed/master_transactions9.csv"
OUTPUT_FILE = "flagged_repeated_receiver_wallets9.csv"

# Thresholds
MIN_REPEAT_COUNT = 3
TIME_WINDOW_SECONDS = 60 * 60   # 1 hour

# Data structure:
# sender -> receiver -> list of timestamps
wallet_routes = defaultdict(lambda: defaultdict(list))

# -------------------------------------------------
# Load transactions
# -------------------------------------------------
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        sender = row["from_address"].lower()
        receiver = row["to_address"].lower()
        ts = int(row["timestamp"])

        # Ignore contract creations / missing receivers
        if not receiver:
            continue

        wallet_routes[sender][receiver].append(ts)

# -------------------------------------------------
# Detect repeated receiver pattern
# -------------------------------------------------
flagged_wallets = []

for sender, receivers in wallet_routes.items():
    for receiver, timestamps in receivers.items():
        if len(timestamps) < MIN_REPEAT_COUNT:
            continue

        timestamps.sort()

        window_span = timestamps[-1] - timestamps[0]

        if window_span <= TIME_WINDOW_SECONDS:
            flagged_wallets.append({
                "wallet_address": sender,
                "receiver_address": receiver,
                "tx_count": len(timestamps),
                "time_span_seconds": window_span,
                "reason": "Repeated transfers to same receiver in short time window"
            })

# -------------------------------------------------
# Write output
# -------------------------------------------------
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "wallet_address",
        "receiver_address",
        "tx_count",
        "time_span_seconds",
        "reason"
    ])

    for w in flagged_wallets:
        writer.writerow([
            w["wallet_address"],
            w["receiver_address"],
            w["tx_count"],
            w["time_span_seconds"],
            w["reason"]
        ])

print(f"Repeated receiver heuristic complete. {len(flagged_wallets)} wallets flagged.")
