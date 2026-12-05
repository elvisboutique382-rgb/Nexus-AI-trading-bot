from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field, ConfigDict

AssetClass = Literal["stock", "forex", "crypto", "commodity", "index"]

class Bar(BaseModel):
    timestamp: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: float = Field(ge=0)

class ScanRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=40)
    asset_class: AssetClass
    timeframe: str = "1h"
    bars: list[Bar] = Field(min_length=2, max_length=5000)

class RiskRequest(BaseModel):
    equity: float = Field(gt=0)
    entry: float = Field(gt=0)
    stop: float = Field(gt=0)
    risk_pct: float = Field(default=0.25, gt=0, le=1)
    daily_pnl: float = 0.0
    open_exposure_pct: float = Field(default=0, ge=0)

class PaperOrderRequest(BaseModel):
    symbol: str
    side: Literal["buy", "sell"]
    quantity: float = Field(gt=0)
    order_type: Literal["market", "limit"] = "market"
    limit_price: Optional[float] = Field(default=None, gt=0)

class BacktestRequest(BaseModel):
    initial_cash: float = Field(default=10000, gt=0)
    bars: list[Bar] = Field(min_length=30, max_length=10000)
    fast_ema: int = Field(default=12, ge=2, le=200)
    slow_ema: int = Field(default=26, ge=3, le=300)
    fee_bps: float = Field(default=5, ge=0, le=100)

class StrategyDefinition(BaseModel):
    name: str
    description: str = ""
    asset_classes: list[AssetClass]
    timeframe: str = "1h"
    entry_rules: list[dict] = Field(default_factory=list)
    exit_rules: list[dict] = Field(default_factory=list)
    risk_pct: float = Field(default=0.25, gt=0, le=1)
    model_config = ConfigDict(extra="forbid")

class MarketSnapshotRequest(BaseModel):
    symbol: str = Field(min_length=1, max_length=40)
    asset_class: Literal["stock", "forex", "crypto"]
    price: float = Field(gt=0)
    change_pct: float = 0
    volume: float = Field(default=0, ge=0)
    source: str = Field(default="manual_or_test_feed", max_length=80)

class StrategyProposalRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    changes: dict
    reason: str = Field(min_length=5, max_length=1000)

class StrategyEvaluationRequest(BaseModel):
    backtest_passed: bool
    walk_forward_passed: bool
    human_approved: bool = False
