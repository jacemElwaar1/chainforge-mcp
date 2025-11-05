from werkzeug.security import generate_password_hash
from db.base import SessionLocal
from db.models import User
from auth.jwt_utils import create_access_token

name= "register_user"
description = "Register a new user and return a JWT token"
input_schema = {
    "type" : "object",
    "properties": {
        "username": {"type" : "string"},
        "email": {"type": "string"},
        "password": {"type": "string"}
    },
    
    "required": ["username", "email", "password"]
    
}


def handler(args):
    db = SessionLocal()
    
    try:
        if db.query(User).filter_by(email=args["email"]).first():
            raise Exception("Email already exists")
        user = User(
            username = args["username"],
            email=args["email"],
            password_hash= generate_password_hash(args["password"])
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        token = create_access_token({"sub": user.email})
        
        return {
            "content" : [{"type": "text", "text": f"User {user.username}"}],
            "is_error": False, 
            "meta": {"token": token}
        }
    finally:
        db.close()
        
        
        
