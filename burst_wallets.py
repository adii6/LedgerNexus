import csv

INPUT_FILE = "wallet_time_summary9.csv"
OUTPUT_FILE = "flagged_burst_wallets9.csv"

# Burst heuristic thresholds (activation-stage)
MIN_TX_COUNT = 3
MIN_VALID_DURATION = 60          # seconds (avoid timestamp artifacts)
MAX_ACTIVE_DURATION = 30 * 60    # 30 minutes
MIN_TX_PER_HOUR = 10             # activation threshold (adjusted)

flagged_wallets = []

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        wallet = row["wallet_address"]
        tx_count = int(row["tx_count"])
        duration = int(row["active_duration_seconds"])
        tx_per_hour = float(row["tx_per_hour"])

        # Gate 1: enough repetitions to show intent
        if tx_count < MIN_TX_COUNT:
            continue

        # Gate 2: time window must be meaningful
        if duration < MIN_VALID_DURATION:
            continue

        # Gate 3: burst / activation behavior
        if duration <= MAX_ACTIVE_DURATION and tx_per_hour >= MIN_TX_PER_HOUR:
            flagged_wallets.append({
                "wallet_address": wallet,
                "tx_count": tx_count,
                "active_duration_seconds": duration,
                "tx_per_hour": tx_per_hour,
                "reason": "Activation burst (>=10 tx/hour in short window)"
            })

# Write output
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow([
        "wallet_address",
        "tx_count",
        "active_duration_seconds",
        "tx_per_hour",
        "reason"
    ])

    for w in flagged_wallets:
        writer.writerow([
            w["wallet_address"],
            w["tx_count"],
            w["active_duration_seconds"],
            round(w["tx_per_hour"], 2),
            w["reason"]
        ])

print(f"Burst heuristic complete. {len(flagged_wallets)} wallets flagged.")
