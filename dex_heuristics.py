import requests
from datetime import datetime

ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/tkyMf_5rQbvBd_wW4h9S8"

MINT_TOPIC = "0x4c209b5fc8ad50758f13e2e1088ba56f5e8c7c0d9b6e0c8c4e5f1c5a9c5f5e4f"
BURN_TOPIC = "0xdccd412f0b1252819cb1fd330b93224ca42612892bb3f4f789976e6d81936496"


def fetch_pair_events(pair_address, from_block, to_block):

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "eth_getLogs",
        "params": [{
            "fromBlock": hex(from_block),
            "toBlock": hex(to_block),
            "address": pair_address,
            "topics": [[MINT_TOPIC, BURN_TOPIC]]
        }]
    }

    try:
        r = requests.post(ALCHEMY_URL, json=payload, timeout=20)
        data = r.json()
        return data.get("result", [])
    except Exception as e:
        print("dex heuristic fetch error:", e)
        return []


def analyze_liquidity_behavior(events):
    """
    Detect rug patterns from Mint/Burn sequence
    """

    mint_blocks = []
    burn_blocks = []

    for ev in events:
        topic0 = ev["topics"][0]
        block = int(ev["blockNumber"], 16)

        if topic0 == MINT_TOPIC:
            mint_blocks.append(block)
        elif topic0 == BURN_TOPIC:
            burn_blocks.append(block)

    if not mint_blocks:
        return {
            "liquidity_added": False,
            "liquidity_removed": False,
            "rug_risk": "No liquidity added yet"
        }

    if not burn_blocks:
        return {
            "liquidity_added": True,
            "liquidity_removed": False,
            "rug_risk": "Liquidity still present"
        }

    first_mint = min(mint_blocks)
    first_burn = min(burn_blocks)

    blocks_to_rug = first_burn - first_mint

    if blocks_to_rug < 500:
        verdict = "Hard rug — liquidity removed quickly"
    elif blocks_to_rug < 5000:
        verdict = "Soft rug — delayed liquidity removal"
    else:
        verdict = "Liquidity removal after long time"

    return {
        "liquidity_added": True,
        "liquidity_removed": True,
        "blocks_to_rug": blocks_to_rug,
        "rug_risk": verdict
    }