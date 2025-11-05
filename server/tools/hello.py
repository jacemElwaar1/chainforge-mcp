from datetime import datetime, timezone

name = "hello"
description = "Returns a friendly and echo the input."
input_schema = {
    "type" : "object",
    "properties": {
        "name": {"type" : "string" , "description": "who to greet" }
    },
    "required": ["name"]
}


def handler(args): 
    user_name = args.get("name", "Stranger")
    return {
        "content" : [{"type" : "text", "text" : f"Hello , {user_name}"}],
        "is_error": False, 
        "meta": {"timestamp" : datetime.now(timezone.utc).isoformat()}
        }   
