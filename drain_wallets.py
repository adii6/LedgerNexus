import csv
from collections import defaultdict

INPUT_FILE = "processed/master_transactions9.csv"
OUTPUT_FILE = "flagged_drain_wallets9.csv"

# Drain thresholds (HIGH confidence)
MIN_TOTAL_RECEIVED_ETH = 0.01    # ignore dust / noise
DRAIN_RATIO_THRESHOLD = 0.8      # strong drain signal

wallet_received = defaultdict(float)
wallet_sent = defaultdict(float)

# Read raw transactions
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for row in reader:
        sender = row["from_address"]
        receiver = row["to_address"]
        value = float(row["value_eth"])

        wallet_received[receiver] += value
        wallet_sent[sender] += value

flagged_wallets = []

for wallet in wallet_received:
    received = wallet_received[wallet]
    sent = wallet_sent.get(wallet, 0.0)

    # Ignore wallets with insignificant funds
    if received < MIN_TOTAL_RECEIVED_ETH:
        continue

    drain_ratio = sent / received if received > 0 else 0

    # Strong drain condition
    if drain_ratio >= DRAIN_RATIO_THRESHOLD:
        flagged_wallets.append({
            "wallet_address": wallet,
            "total_received_eth": round(received, 6),
            "total_sent_eth": round(sent, 6),
            "drain_ratio": round(drain_ratio, 2),
            "reason": "Strong drain: >=80% of funds exited"
        })

# Write output
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow([
        "wallet_address",
        "total_received_eth",
        "total_sent_eth",
        "drain_ratio",
        "reason"
    ])

    for w in flagged_wallets:
        writer.writerow([
            w["wallet_address"],
            w["total_received_eth"],
            w["total_sent_eth"],
            w["drain_ratio"],
            w["reason"]
        ])

print(f"Drain heuristic complete. {len(flagged_wallets)} wallets flagged.")
