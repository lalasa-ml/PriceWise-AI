from fastapi import APIRouter, Depends, HTTPException
from models.user import UpdateProfileRequest
from dependencies import get_current_user, get_supabase_client

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=dict)
async def get_my_profile(
    user_id: str = Depends(get_current_user),
    supabase=Depends(get_supabase_client),
):
    try:
        profile = supabase.select_one("profiles", id=user_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        profile["email"] = supabase.get_user_email(user_id)
        return profile
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/me", response_model=dict)
async def update_my_profile(
    body: UpdateProfileRequest,
    user_id: str = Depends(get_current_user),
    supabase=Depends(get_supabase_client),
):
    update_data = body.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    try:
        result = supabase.update("profiles", update_data, id=user_id)
        return result[0] if isinstance(result, list) and result else {}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))