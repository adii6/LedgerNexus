# contract_detector.py

import requests

ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/tkyMf_5rQbvBd_wW4h9S8"


def is_contract(address: str):
    """
    Returns True if address is smart contract, False if normal wallet
    """

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "eth_getCode",
        "params": [address, "latest"]
    }

    r = requests.post(ALCHEMY_URL, json=payload)

    if r.status_code != 200:
        return None

    result = r.json().get("result")

    # If code is not empty, it's a contract
    if result and result != "0x":
        return True

    return False


def get_contract_creator(contract_address: str):
    """
    Fetch deployer of contract using Alchemy trace API
    """

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "alchemy_getAssetTransfers",
        "params": [{
            "fromBlock": "0x0",
            "toBlock": "latest",
            "toAddress": contract_address,
            "category": ["external"],
            "maxCount": "0x1",
            "order": "asc"
        }]
    }

    r = requests.post(ALCHEMY_URL, json=payload)

    if r.status_code != 200:
        return None

    data = r.json().get("result", {}).get("transfers", [])

    if not data:
        return None

    return data[0].get("from")


# -----------------------
# LOCAL TEST
# -----------------------
if __name__ == "__main__":
    addr = input("Enter address: ").strip()
    print("Is contract:", is_contract(addr))
    print("Creator:", get_contract_creator(addr))
