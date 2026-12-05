# NEXUS AI — Full Edition development foundation

NEXUS AI is a multi-market trading research and automation platform foundation for stocks, Forex and crypto. This release expands the starter project with a seven-specialist AI council, optional OpenAI/Gemini/Anthropic provider adapters, market snapshot contracts, a Global Opportunity Radar and gated strategy-evolution proposals.

## Included in this release
- FastAPI backend and responsive browser dashboard
- Seven local specialist roles: technical, momentum, mean reversion, volume flow, trend regime, sentiment (abstains until a feed exists), and risk challenger
- Optional server-side OpenAI, Gemini and Anthropic adapters; providers are called only when configured and `use_external_ai=true`
- Unified stock/Forex/crypto market snapshot schema and development ingestion endpoint
- Global Opportunity Radar ranking ingested snapshots by observed percentage movement
- Strategy-evolution proposal workflow requiring backtest, walk-forward and human approval before manual review eligibility
- EMA/RSI/MACD/ATR/volume indicators, paper broker, risk controls and kill switch
- EMA backtesting, grid/DCA simulators and fee/slippage-aware arbitrage estimator
- OpenAPI documentation at `/docs`

## Run locally
Python 3.11+ recommended.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
cp .env.example .env  # optional; export values into your shell or use your preferred env loader
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` and `http://127.0.0.1:8000/docs`.

## Key Full Edition endpoints
- `GET /api/v2/full-edition/overview` — module and safety status
- `GET /api/v2/ai/providers` — configured provider status (never returns keys)
- `POST /api/v2/ai/council?use_external_ai=false` — run seven specialist agents
- `POST /api/v2/market-data/snapshots` — ingest a development/test snapshot
- `GET /api/v2/market-data/snapshots` — list snapshots
- `GET /api/v2/opportunities/radar` — rank ingested snapshots
- `POST /api/v2/strategy-evolution/proposals` — create a strategy proposal
- `POST /api/v2/strategy-evolution/proposals/{id}/evaluate` — record independent gates and human approval
- Existing `/api/v1` endpoints remain for scanning, risk checks, paper orders, backtests and bot simulations.

## Optional AI providers
Set credentials only in the backend environment:
- `OPENAI_API_KEY` and optional `OPENAI_MODEL`
- `GEMINI_API_KEY` and optional `GEMINI_MODEL`
- `ANTHROPIC_API_KEY` and optional `ANTHROPIC_MODEL`

Never place provider keys in the browser or Android application. Provider output is treated as untrusted research input and cannot directly place orders. External AI calls are disabled by default.

## Important limitations
This is a working development foundation, **not yet the complete production product**. Market snapshots are in-memory and only reflect data submitted to this instance; no exchange or broker live feeds are connected. Paper orders are the only execution path. The seven specialist roles are transparent rule-based agents, while optional external providers add separate opinions; there is no trained or validated predictive model and no calibrated win probability. Strategy proposals cannot self-deploy. Persistent database, authentication/MFA, real-time licensed market feeds, official broker/exchange adapters, native Android app, cloud deployment, marketplace payments, copy-trading execution, push notifications, monitoring and security/compliance review remain future integration work.

Use official, documented and authorized APIs only. Test with demo/testnet accounts. Never grant withdrawal permissions to trading API keys. Do not automate sites through undocumented browser sessions. Backtests and AI outputs do not guarantee future results or profits.
