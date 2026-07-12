from fastapi import Header, HTTPException

from services.supabase_client import supabase


def get_authenticated_user_id(authorization: str = Header(None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentification requise.")

    token = authorization.removeprefix("Bearer ")

    try:
        response = supabase.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Token invalide.")

    if not response or not response.user:
        raise HTTPException(status_code=401, detail="Token invalide.")

    return response.user.id
