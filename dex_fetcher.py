import requests

ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/tkyMf_5rQbvBd_wW4h9S8"

UNISWAP_V2_FACTORY = "0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f"

PAIR_CREATED_TOPIC = "0x0d3648bd0f6ba80134a33ba9275ac585d9d315f0ad8355cddefde31afa28d0e9"


def fetch_new_pairs(from_block: int, to_block: int):
    """
    Fetch Uniswap V2 PairCreated events between blocks
    Returns list of raw logs
    """

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "eth_getLogs",
        "params": [{
            "fromBlock": hex(from_block),
            "toBlock": hex(to_block),
            "address": UNISWAP_V2_FACTORY,
            "topics": [PAIR_CREATED_TOPIC]
        }]
    }

    try:
        r = requests.post(ALCHEMY_URL, json=payload, timeout=20)
        data = r.json()
        return data.get("result", [])
    except Exception as e:
        print("dex_fetcher error:", e)
        return []