"""Market data contracts and in-memory latest snapshots. Connect official feeds via adapters."""
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from typing import Literal

AssetClass=Literal["stock","forex","crypto"]
class MarketSnapshot(BaseModel):
    symbol:str=Field(min_length=1,max_length=40)
    asset_class:AssetClass
    price:float=Field(gt=0)
    change_pct:float=0
    volume:float=Field(default=0,ge=0)
    source:str="manual_or_test_feed"
    observed_at:datetime=Field(default_factory=lambda:datetime.now(timezone.utc))

class MarketRegistry:
    def __init__(self): self._items={}
    def upsert(self,item:MarketSnapshot):
        key=(item.asset_class,item.symbol.upper()); self._items[key]=item.model_copy(update={"symbol":item.symbol.upper()}); return self._items[key]
    def list(self,asset_class=None):
        values=list(self._items.values())
        return [v for v in values if asset_class is None or v.asset_class==asset_class]
    def get(self,asset_class,symbol): return self._items.get((asset_class,symbol.upper()))

market_registry=MarketRegistry()
