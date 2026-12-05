from pydantic import BaseModel, Field
from typing import Literal

class StrategyListing(BaseModel):
    strategy_id: str
    title: str
    description: str
    creator_id: str
    pricing_model: Literal["free","subscription","license"]
    price: float = Field(default=0,ge=0)
    verified_track_record: bool = False
    risk_disclosure: str = "Past performance does not guarantee future results."

class CopySettings(BaseModel):
    source_strategy_id: str
    allocation_pct: float = Field(gt=0,le=100)
    max_daily_loss_pct: float = Field(gt=0,le=5)
    paper_only: bool = True
