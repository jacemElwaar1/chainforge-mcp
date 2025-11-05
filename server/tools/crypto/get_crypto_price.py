import requests

name = "get_crypto_price"
description = "Fetch the current price and market info for a given cryptocurrency."
input_schema = {
    "type": "object",
    "properties": {
        "symbol": {"type": "string", "description": "Cryptocurrency ID or symbol (e.g. bitcoin, ethereum, solana)"},
        "vs_currency": {"type": "string", "default": "usd"}
    },
    "required": ["symbol"]
}

def handler(args):
    symbol = args.get("symbol", "").lower()
    vs_currency = args.get("vs_currency", "usd").lower()

    # ---- Try direct ID lookup first ----
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": symbol, "vs_currencies": vs_currency}
    res = requests.get(url, params=params)

    if res.status_code == 200 and res.json().get(symbol):
        data = res.json()[symbol]
        return {
            "content": [
                {
                    "type": "json",
                    "data": {
                        "symbol": symbol.upper(),
                        "price": data[vs_currency],
                    }
                },
                {
                    "type": "text",
                    "text": f"💰 {symbol.upper()} price: {data[vs_currency]} {vs_currency.upper()}"
                }
            ],
            "is_error": False
        }

    # ---- If not found, search CoinGecko list ----
    search_url = "https://api.coingecko.com/api/v3/coins/list"
    search_res = requests.get(search_url)

    if search_res.status_code != 200:
        return {
            "content": [{"type": "text", "text": f"❌ Failed to fetch coin list ({search_res.status_code})"}],
            "is_error": True
        }

    coins = search_res.json()
    match = next((c for c in coins if c["symbol"].lower() == symbol), None)
    if not match:
        return {
            "content": [{"type": "text", "text": f"⚠️ Unknown symbol: {symbol}"}],
            "is_error": True
        }

    # Retry using found ID
    valid_id = match["id"]
    retry = requests.get(url, params={"ids": valid_id, "vs_currencies": vs_currency})
    if retry.status_code != 200 or valid_id not in retry.json():
        return {
            "content": [{"type": "text", "text": f"❌ Could not fetch price for {symbol}"}],
            "is_error": True
        }

    data = retry.json()[valid_id]
    return {
        "content": [
            {
                "type": "json",
                "data": {
                    "id": valid_id,
                    "symbol": symbol.upper(),
                    "price": data[vs_currency]
                }
            },
            {"type": "text", "text": f"💰 {symbol.upper()} price: {data[vs_currency]} {vs_currency.upper()}"}
        ],
        "is_error": False
    }
