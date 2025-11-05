import requests
import pandas as pd 

name ="get_market_trends"
description = "Return the top trending cryptocurrencies on CoinGeko."
input_schema = {"type": "object",  "properties": {}}


def handler(args):
    url = "https://api.coingecko.com/api/v3/search/trending"
    res = requests.get(url)
    
    if res.status_code != 200:
        return {"content": [{"type": "text", "text":"Failed to fetch trends"}],  "is_error": True}

    coins = res.json()["coins"]
    
    data = [
        {
            "rank" : idx + 1,
            "symbol" : c["item"]["symbol"],
            "name": c["item"]["name"],
            "market_cap_rank": c["item"]["market_cap_rank"],
            "score": c["item"]["score"] 
        }
       for idx, c in enumerate(coins)   
    ]  
    
    df = pd.DataFrame(data)
    
    summary = "\n".join([f"{r['rank']}. {r['name']} ({r['symbol']})" for _,r in df.iterrows()])
    
    return {
        "content": [
            
            {"type": "json", "data":  data},
            {"type": "text",  "text": f"Top Trending Coins \n {summary}"}
        ],
        "is_error":False
        
    }
    