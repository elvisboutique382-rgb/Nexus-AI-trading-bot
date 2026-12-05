from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from app.config import settings
from app.schemas import (ScanRequest, RiskRequest, PaperOrderRequest, BacktestRequest,
                         MarketSnapshotRequest, StrategyProposalRequest, StrategyEvaluationRequest)
from app.indicators import enrich
from app.ai_council import council
from app.ai_providers import provider_status
from app.risk import size_position, kill_switch
from app.adapters.paper import paper_broker
from app.backtest import ema_backtest
from app.strategies import STRATEGIES, grid_levels, dca_schedule
from app.arbitrage import estimate_spread_opportunity
from app.market_data import MarketSnapshot, market_registry
from app.opportunity_radar import scan_radar
from app.strategy_evolution import evolution

app = FastAPI(title=settings.app_name, version="2.0.0", description="NEXUS AI Full Edition — research, simulation and risk-controlled trading infrastructure")
journal = []

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    with open("app/static/index.html", encoding="utf-8") as f: return f.read()

@app.get("/api/v1/health")
async def health():
    return {"status":"ok","version":"2.0.0","environment":settings.environment,"execution_mode":"paper","live_trading_enabled":False,"kill_switch_active":kill_switch.active}

@app.get("/api/v2/full-edition/overview")
async def full_edition_overview():
    return {"product":"NEXUS AI Full Edition","version":"2.0.0","markets":["stocks","forex","crypto"],
      "ai_council_roles":["technical","momentum","mean_reversion","volume_flow","trend_regime","sentiment","risk_challenger"],
      "ai_providers":provider_status(),"modules":{"global_opportunity_radar":True,"strategy_evolution_proposals":True,"paper_execution":True,"backtesting":True,"grid_dca_arbitrage_simulators":True,"live_execution":False,"native_android_app":False,"persistent_database":False},
      "safety":{"live_trading_enabled":False,"automatic_strategy_deployment":False,"withdrawal_permissions":"not supported","execution_mode":"paper only"}}

@app.get("/api/v2/ai/providers")
async def ai_providers(): return {"providers":provider_status(),"note":"Keys are read from server environment and are never returned."}

@app.post("/api/v1/scan")
async def scan(req: ScanRequest, use_external_ai: bool = Query(default=False)):
    bars=[b.model_dump() for b in req.bars]
    ind=enrich(bars)
    decision=await council.decide(ind,use_external=use_external_ai)
    return {"symbol":req.symbol.upper(),"asset_class":req.asset_class,"timeframe":req.timeframe,
      "indicators":ind,"ai_council":decision,"trade_action":"watch_only" if decision["direction"]=="neutral" else "research_signal_only","execution":"disabled"}

@app.post("/api/v2/ai/council")
async def run_council(req: ScanRequest, use_external_ai: bool = Query(default=False)):
    ind=enrich([b.model_dump() for b in req.bars])
    return {"symbol":req.symbol.upper(),"asset_class":req.asset_class,"indicators":ind,"council":await council.decide(ind,use_external=use_external_ai)}

@app.post("/api/v2/market-data/snapshots")
async def ingest_market_snapshot(req: MarketSnapshotRequest):
    item=market_registry.upsert(MarketSnapshot(**req.model_dump()))
    return {"accepted":True,"snapshot":item.model_dump(mode="json"),"note":"Development in-memory ingestion endpoint; connect licensed official feeds for production."}

@app.get("/api/v2/market-data/snapshots")
async def list_market_snapshots(asset_class: str | None = Query(default=None, pattern="^(stock|forex|crypto)$")):
    return {"count":len(market_registry.list(asset_class)),"items":[x.model_dump(mode="json") for x in market_registry.list(asset_class)]}

@app.get("/api/v2/opportunities/radar")
async def opportunity_radar(min_abs_change_pct: float = 1.0, limit: int = 25):
    try: return {"count":len(scan_radar(min_abs_change_pct,limit)),"opportunities":scan_radar(min_abs_change_pct,limit),"note":"Ranks submitted snapshots only; not a live market feed or execution recommendation."}
    except ValueError as e: raise HTTPException(400,str(e))

@app.post("/api/v1/risk/check")
async def risk_check(req: RiskRequest):
    if kill_switch.active: return {"approved":False,"quantity":0,"risk_amount":0,"reasons":[f"Kill switch active: {kill_switch.reason}"]}
    return size_position(req.equity,req.entry,req.stop,req.risk_pct,req.daily_pnl,req.open_exposure_pct).__dict__

@app.post("/api/v1/paper/orders")
async def paper_order(req: PaperOrderRequest):
    if kill_switch.active: raise HTTPException(423,f"Kill switch active: {kill_switch.reason}")
    order=await paper_broker.place_order(**req.model_dump()); journal.append(order); return order

@app.get("/api/v1/paper/orders")
async def orders(): return paper_broker.orders

@app.post("/api/v1/kill-switch/engage")
async def engage(reason: str = "Manual emergency stop"):
    kill_switch.engage(reason); return {"active":True,"reason":reason}

@app.post("/api/v1/kill-switch/reset")
async def reset():
    kill_switch.reset(); return {"active":False}

@app.get("/api/v1/strategies")
async def strategies(): return STRATEGIES

@app.post("/api/v1/backtest/ema")
async def backtest(req: BacktestRequest):
    try: return ema_backtest([b.model_dump() for b in req.bars],req.initial_cash,req.fast_ema,req.slow_ema,req.fee_bps)
    except ValueError as e: raise HTTPException(400,str(e))

@app.post("/api/v2/strategy-evolution/proposals")
async def create_strategy_proposal(req: StrategyProposalRequest):
    return evolution.propose(req.name,req.changes,req.reason)

@app.get("/api/v2/strategy-evolution/proposals")
async def list_strategy_proposals(): return {"items":evolution.proposals}

@app.post("/api/v2/strategy-evolution/proposals/{proposal_id}/evaluate")
async def evaluate_strategy_proposal(proposal_id: str, req: StrategyEvaluationRequest):
    try: return evolution.evaluate(proposal_id,req.backtest_passed,req.walk_forward_passed,req.human_approved)
    except KeyError as e: raise HTTPException(404,str(e))

@app.get("/api/v1/bots/grid")
async def grid(lower:float,upper:float,levels:int=10):
    try: return {"mode":"simulation_only","levels":grid_levels(lower,upper,levels)}
    except ValueError as e: raise HTTPException(400,str(e))

@app.get("/api/v1/bots/dca")
async def dca(budget:float,purchases:int=10):
    try: return {"mode":"simulation_only","schedule":dca_schedule(budget,purchases)}
    except ValueError as e: raise HTTPException(400,str(e))

@app.get("/api/v1/arbitrage/estimate")
async def arbitrage(buy_price:float,sell_price:float,quantity:float,buy_fee_pct:float=.1,sell_fee_pct:float=.1,slippage_pct:float=.05,transfer_cost:float=0):
    try: return estimate_spread_opportunity(buy_price,sell_price,quantity,buy_fee_pct,sell_fee_pct,slippage_pct,transfer_cost)
    except ValueError as e: raise HTTPException(400,str(e))

@app.get("/api/v1/portfolio/summary")
async def portfolio(): return {"mode":"paper","orders_count":len(journal),"note":"Persistent account integrations are not yet configured."}

@app.get("/api/v1/alerts")
async def alerts(): return {"channels":["in_app"],"configured":False,"note":"Add push/email/Telegram providers."}
