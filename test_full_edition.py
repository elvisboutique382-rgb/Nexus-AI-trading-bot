import pytest
from app.market_data import MarketSnapshot, MarketRegistry
from app.opportunity_radar import scan_radar
from app.strategy_evolution import StrategyEvolution
from app.ai_council import council

@pytest.mark.asyncio
async def test_seven_specialist_council_is_research_only():
    result=await council.decide({"ema_fast":102,"ema_slow":100,"macd":2,"macd_signal":1,"rsi_14":55,"volume_zscore":1.2,"last_price":103})
    assert len(result["opinions"]) == 7
    assert result["execution_approved"] is False
    assert result["confidence_is_calibrated"] is False

def test_strategy_promotion_requires_all_gates():
    engine=StrategyEvolution(); p=engine.propose("Test strategy",{"fast":10},"Test proposal")
    result=engine.evaluate(p["id"],True,True,False)
    assert result["status"] == "not_approved"
    result=engine.evaluate(p["id"],True,True,True)
    assert result["status"] == "eligible_for_manual_review"

def test_radar_uses_ingested_snapshots_only():
    from app.market_data import market_registry
    market_registry._items.clear()
    market_registry.upsert(MarketSnapshot(symbol="BTCUSDT",asset_class="crypto",price=90000,change_pct=3.2,volume=1000))
    found=scan_radar(1,10)
    assert found[0]["symbol"] == "BTCUSDT"
    assert found[0]["execution_ready"] is False
