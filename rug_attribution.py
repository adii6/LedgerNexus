import requests

ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/tkyMf_5rQbvBd_wW4h9S8"

UNISWAP_V2_FACTORY = "0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f"

PAIR_CREATED_TOPIC = "0x0d3648bd0f6ba80134a33ba9275ac585d9d315f0ad8355cddefde31afa28d0e9"


# --------------------------------
# 1. Find token creator
# --------------------------------
def get_contract_creator(contract_address):

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "alchemy_getTransactionReceipts",
        "params": [{
            "blockHash": None,
            "contractAddresses": [contract_address]
        }]
    }

    try:
        r = requests.post(ALCHEMY_URL, json=payload, timeout=20)
        data = r.json()
        receipts = data.get("result", {}).get("receipts", [])

        if receipts:
            return receipts[0].get("from")

    except Exception as e:
        print("creator fetch error:", e)

    return None


# --------------------------------
# 2. Find Uniswap pair for token
# --------------------------------
def get_uniswap_pair(token_address, from_block=0, to_block="latest"):

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "eth_getLogs",
        "params": [{
            "fromBlock": hex(from_block),
            "toBlock": to_block if isinstance(to_block, str) else hex(to_block),
            "address": UNISWAP_V2_FACTORY,
            "topics": [PAIR_CREATED_TOPIC, None, None]
        }]
    }

    try:
        r = requests.post(ALCHEMY_URL, json=payload, timeout=20)
        logs = r.json().get("result", [])

        for log in logs:
            data = log["data"]
            pair_address = "0x" + data[-40:]
            return pair_address

    except Exception as e:
        print("pair fetch error:", e)

    return None
