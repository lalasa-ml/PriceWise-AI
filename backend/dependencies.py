from fastapi import HTTPException, Header
from supabase_client import SupabaseClient


def get_supabase_client() -> SupabaseClient:
    return SupabaseClient()


def get_current_user(authorization: str = Header(...)) -> str:
    """Verify the Supabase JWT and return the user ID."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    token = authorization.split(" ")[1]

    try:
        client = SupabaseClient()
        user = client.get_user(token)
        user_id = user.get("id", "")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Auth error: {e}")