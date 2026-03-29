def analyze_token_scam_patterns(transfers, creator_address):

    if not transfers:
        return {
            "is_scam": False,
            "signals": [],
            "reason": "No token activity found"
        }

    signals = []

    total_supply_moved = sum(t["value"] for t in transfers)

    creator_received = sum(t["value"] for t in transfers if t["to"] == creator_address)
    creator_sent = sum(t["value"] for t in transfers if t["from"] == creator_address)

    creator_share = creator_received / total_supply_moved if total_supply_moved else 0

    # 🚨 Creator controls supply
    if creator_share > 0.4:
        signals.append("Creator holds large share of token supply")

    # 🚨 Creator dumping
    if creator_sent > creator_received * 0.7:
        signals.append("Creator dumped majority of received tokens")

    # 🚨 Honeypot behavior
    buys = [t for t in transfers if t["to"] != creator_address]
    sells = [t for t in transfers if t["from"] != creator_address]

    if len(buys) > 20 and len(sells) < 3:
        signals.append("Many buys but almost no sells (honeypot pattern)")

    # 🚨 Pump then rug
    blocks = [t["block"] for t in transfers]
    if blocks and max(blocks) - min(blocks) < 100 and len(transfers) > 50:
        signals.append("High activity in short time window (pump and rug pattern)")

    return {
        "is_scam": len(signals) >= 2,
        "signals": signals,
        "reason": " | ".join(signals) if signals else "No strong scam signals detected"
    }
