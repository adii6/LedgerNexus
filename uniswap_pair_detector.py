# detectors/uniswap_pair_detector.py

import requests

ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/tkyMf_5rQbvBd_wW4h9S8"

UNISWAP_V2_FACTORY = "0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f"

# keccak256("PairCreated(address,address,address)")
PAIR_CREATED_TOPIC = "0x0d3648bd0f6ba80134a33ba9275ac585d9d315f0ad8355cddefde31afa28d0e9"


def get_uniswap_v2_pair(token_address: str):

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "eth_getLogs",
        "params": [{
            "address": UNISWAP_V2_FACTORY,
            "fromBlock": "0x0",
            "toBlock": "latest",
            "topics": [PAIR_CREATED_TOPIC]
        }]
    }

    r = requests.post(ALCHEMY_URL, json=payload, timeout=30)
    logs = r.json().get("result", [])

    token = token_address.lower().replace("0x", "")

    for log in logs:
        t1 = log["topics"][1][-40:]
        t2 = log["topics"][2][-40:]

        if token in (t1, t2):
            pair = "0x" + log["data"][-40:]
            return pair.lower()

    return None