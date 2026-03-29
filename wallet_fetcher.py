# wallet_fetcher.py

import requests

ALCHEMY_URL = "https://eth-mainnet.g.alchemy.com/v2/tkyMf_5rQbvBd_wW4h9S8"


def _call_alchemy(payload):
    r = requests.post(ALCHEMY_URL, json=payload, timeout=25)
    return r.json().get("result", {}).get("transfers", [])


def fetch_wallet_transfers(address, max_count=200):
    try:
        incoming_payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "alchemy_getAssetTransfers",
            "params": [{
                "fromBlock": "0x0",
                "toBlock": "latest",
                "toAddress": address,
                "withMetadata": True,
                "excludeZeroValue": True,
                "maxCount": hex(max_count),
                "category": ["external", "erc20", "internal"]
            }]
        }

        outgoing_payload = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "alchemy_getAssetTransfers",
            "params": [{
                "fromBlock": "0x0",
                "toBlock": "latest",
                "fromAddress": address,
                "withMetadata": True,
                "excludeZeroValue": True,
                "maxCount": hex(max_count),
                "category": ["external", "erc20", "internal"]
            }]
        }

        incoming = _call_alchemy(incoming_payload)
        outgoing = _call_alchemy(outgoing_payload)

        return incoming + outgoing

    except Exception as e:
        print("wallet_fetcher error:", e)
        return []


def fetch_token_transfers(contract_address, max_count=200):
    try:
        payload = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "alchemy_getAssetTransfers",
            "params": [{
                "fromBlock": "0x0",
                "toBlock": "latest",
                "contractAddresses": [contract_address],
                "withMetadata": True,
                "excludeZeroValue": True,
                "maxCount": hex(max_count),
                "category": ["erc20"]
            }]
        }

        r = requests.post(ALCHEMY_URL, json=payload, timeout=25)
        data = r.json()

        return data.get("result", {}).get("transfers", [])

    except Exception as e:
        print("token_fetcher error:", e)
        return []