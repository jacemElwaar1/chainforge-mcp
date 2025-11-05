from db.base import SessionLocal
from db.models import User
from auth.jwt_utils import verify_token

name = "list_users"
description = "List all registered users (requires JWT token)"
input = {
    "type" : "object",
    "properties" : {"token" : {"type": "string"}}, 
    "required" : ["token"] 
}

def handler(args):
    token = args.get("token")
    verify_token(token)
    
    
    db = SessionLocal()
    
    
    try:
        users = db.query(User).all()
        data = [{"id": u.id, "username": u.username,  "email" : u.email} for u in users]
        return {"content": [{"type": "json",  "data": data }], "is_error" : False }
    finally: 
        db.close() 