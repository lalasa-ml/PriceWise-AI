from fastapi import APIRouter, Depends, HTTPException
from models.analysis import CreateAnalysisRequest
from services.analysis_service import run_analysis
from services.ai_service import identify_product_from_image
from dependencies import get_current_user, get_supabase_client

router = APIRouter(prefix="/analyses", tags=["analyses"])


@router.post("/", response_model=dict)
async def create_analysis(
    body: CreateAnalysisRequest,
    user_id: str = Depends(get_current_user),
    supabase=Depends(get_supabase_client),
):
    # Check credit limit
    profile = supabase.select_one(
        "profiles", columns="credits_used,credits_limit", id=user_id
    )
    if profile and profile["credits_used"] >= profile["credits_limit"]:
        raise HTTPException(
            status_code=429,
            detail="Monthly analysis limit reached. Upgrade to Pro for more.",
        )

    # Run the analysis pipeline
    result = run_analysis(
        product_name=body.product_name,
        category=body.category,
        description=body.description,
        cost_price=body.cost_price,
        image_url=body.image_url,
    )

    recommendation = result["recommendation"]
    competitor_prices = result["competitor_prices"]

    # Save to database
    analysis_data = {
        "user_id": user_id,
        "product_name": body.product_name,
        "category": body.category,
        "description": body.description,
        "image_url": body.image_url,
        "cost_price": body.cost_price,
        "recommended_price": recommendation.get("recommended_price"),
        "price_floor": recommendation.get("price_floor"),
        "price_ceiling": recommendation.get("price_ceiling"),
        "market_position": recommendation.get("market_position"),
        "confidence": recommendation.get("confidence"),
        "rationale": recommendation.get("rationale"),
        "competitor_prices": competitor_prices,
        "status": "completed",
    }

    saved = supabase.insert("analyses", analysis_data)

    # Increment credit usage
    if profile:
        supabase.update(
            "profiles",
            {"credits_used": profile["credits_used"] + 1},
            id=user_id,
        )

    saved["implied_margin_pct"] = recommendation.get("implied_margin_pct")
    return saved


@router.get("/", response_model=list)
async def list_analyses(
    page: int = 1,
    limit: int = 20,
    saved_only: bool = False,
    user_id: str = Depends(get_current_user),
    supabase=Depends(get_supabase_client),
):
    offset = (page - 1) * limit
    filters = {
        "user_id": user_id,
    }

    if saved_only:
        filters["is_saved"] = True
    return supabase.select_many(
        "analyses",
        columns="*",
        order="created_at.desc",
        limit=limit,
        offset=offset,
        **filters
    )


@router.get("/{analysis_id}", response_model=dict)
async def get_analysis(
    analysis_id: str,
    user_id: str = Depends(get_current_user),
    supabase=Depends(get_supabase_client),
):
    row = supabase.select_one("analyses", id=analysis_id, user_id=user_id)
    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return row


@router.patch("/{analysis_id}/save", response_model=dict)
async def toggle_save_analysis(
    analysis_id: str,
    user_id: str = Depends(get_current_user),
    supabase=Depends(get_supabase_client),
):
    existing = supabase.select_one(
        "analyses", columns="is_saved", id=analysis_id, user_id=user_id
    )
    if not existing:
        raise HTTPException(status_code=404, detail="Analysis not found")

    new_saved = not existing.get("is_saved", False)
    supabase.update("analyses", {"is_saved": new_saved}, id=analysis_id, user_id=user_id)
    return {"id": analysis_id, "is_saved": new_saved}


@router.post("/identify-image", response_model=dict)
async def identify_image(
    image_url: str,
    user_id: str = Depends(get_current_user),
):
    result = identify_product_from_image(image_url)
    return result