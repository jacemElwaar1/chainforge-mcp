import requests


name="compare_portfolio"
description = "Compare a crypto portfolio and compute total value and weights."
input_schema = {
    "type": "objects",
    "properties":{
        "portfolio":{
            "type": "objects",
            "description": "dictionnary of {symbol : amount}",
            "example": {"btc": 0.5, "eth": 0.5,"sol": 10 }
            
        }, 
        "vs_currency": {"type":"string", "default": "usd"}
    }, 
    "required": {"portfolio"}
}



def handler(args):
    portfolio = args.get("portfolio", {})
    vs_currency = args.get("vs_currency", "usd").lower()
    
    ids = ",".join(portfolio.keys())
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": ids, "vs_currencies": vs_currency}
    res = requests.get(url, params=params)
    
    if res.status_code != 200: 
        return {"content":  [{"type": "text" , "text": "Failed to fetch prices"}],  "is_error": True}
    
    prices = res.json()
    total_value = 0
    detailed = []
    
    for sym, amount in portfolio.items():
        sym_data = prices.get(sym)
        if not sym_data:
            continue
        value = sym_data[vs_currency] * amount
        total_value += value
        detailed.append({"symbol": sym.upper(),  "amount": amount,  "price": sym_data[vs_currency],  "value": value})
        
    for d in detailed:
        d["weight_%"] = round((d["value"]/ total_value)*100, 2)
            
    return {
        "content": [
            {"type": "json", "data": {"portfolio": detailed, "total_value": total_value}},
            {"type": "text", "text": f"💼 Total Portfolio Value: {total_value:.2f} {vs_currency.upper()}"}
        ],
        "is_error": False
    }
    