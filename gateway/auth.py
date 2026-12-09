import jwt
from fastapi import HTTPException
from config import JWT_SECRET, PUBLIC_ROUTES

def is_public(path):
    """Renvoie True si le path a pas besoin de JWT."""
    for public_path in PUBLIC_ROUTES:
        if path.startswith(public_path):
            return True
    return False

def verify_jwt(authorization):
    """Verifie le header -> Authorization Bearer token"""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token manquant")

    token = authorization.replace("Bearer ", "")

    try:
        jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token invalide")
