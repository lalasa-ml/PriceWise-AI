from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CompetitorPrice(BaseModel):
    source_name: str
    product_title: str
    price: float
    is_mock: bool = True


class Recommendation(BaseModel):
    recommended_price: float
    price_floor: float
    price_ceiling: float
    market_position: str  # budget | mid_market | premium
    confidence: str       # low | medium | high
    rationale: str
    implied_margin_pct: Optional[float] = None


class CreateAnalysisRequest(BaseModel):
    product_name: str
    category: str
    description: Optional[str] = None
    cost_price: Optional[float] = None
    image_url: Optional[str] = None


class AnalysisResponse(BaseModel):
    id: str
    user_id: str
    product_name: str
    category: str
    description: Optional[str]
    image_url: Optional[str]
    cost_price: Optional[float]
    recommended_price: Optional[float]
    price_floor: Optional[float]
    price_ceiling: Optional[float]
    market_position: Optional[str]
    confidence: Optional[str]
    rationale: Optional[str]
    competitor_prices: Optional[List[CompetitorPrice]]
    status: str
    is_saved: bool
    created_at: datetime


class AnalysisSummary(BaseModel):
    id: str
    product_name: str
    category: str
    image_url: Optional[str]
    recommended_price: Optional[float]
    market_position: Optional[str]
    is_saved: bool
    created_at: datetime