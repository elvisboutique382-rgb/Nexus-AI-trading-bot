# Official integration plan
- MT5: broker-approved demo connection through an MQL5 EA or isolated Windows/VPS bridge.
- MT4: broker-supported EA integration.
- BTC Dana: verify the exact product and documented API; user's previously mentioned MT5 account was demo.
- Crypto exchanges: official REST/WebSocket API, testnet first, read-only keys initially.
- Stocks: broker API and licensed market-data feed.
- Pocket Option/Pocket Broker: no browser automation or undocumented endpoints; integrate only with express provider authorisation and documented API.
Each adapter needs permission checks, quote freshness, idempotent orders, fill reconciliation, rate-limit handling,
retry policy, audit logs and server-side risk gating. Never request withdrawal permissions.
