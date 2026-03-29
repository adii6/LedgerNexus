import csv
from collections import defaultdict

INPUT_FILE = "processed/master_transactions9.csv"
OUTPUT_FILE = "flagged_fanin_wallets9.csv"

# Fan-in thresholds
MIN_UNIQUE_SENDERS = 3

wallet_senders = defaultdict(set)

# Read raw transactions
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        sender = row["from_address"]
        receiver = row["to_address"]

        # Track who sends to whom
        wallet_senders[receiver].add(sender)

# Identify fan-in wallets
flagged = []

for wallet, senders in wallet_senders.items():
    if len(senders) >= MIN_UNIQUE_SENDERS:
        flagged.append({
            "wallet_address": wallet,
            "unique_senders": len(senders),
            "reason": "Fan-in: multiple unique senders"
        })

# Write output
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow([
        "wallet_address",
        "unique_senders",
        "reason"
    ])

    for w in flagged:
        writer.writerow([
            w["wallet_address"],
            w["unique_senders"],
            w["reason"]
        ])

print(f"Step 4 fan-in complete. {len(flagged)} wallets flagged.")
