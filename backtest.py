import pandas as pd

def ema_backtest(bars, initial_cash, fast, slow, fee_bps):
    if fast >= slow: raise ValueError("fast_ema must be smaller than slow_ema")
    df = pd.DataFrame(bars)
    c = df.close.astype(float)
    df["fast"], df["slow"] = c.ewm(span=fast,adjust=False).mean(), c.ewm(span=slow,adjust=False).mean()
    df["position"] = (df.fast > df.slow).astype(int).shift(1).fillna(0)
    df["returns"] = c.pct_change().fillna(0)
    turnover = df.position.diff().abs().fillna(0)
    df["strategy"] = df.position*df.returns - turnover*fee_bps/10000
    equity = initial_cash*(1+df.strategy).cumprod()
    dd = equity/equity.cummax()-1
    return {"initial_cash":initial_cash,"final_equity":round(float(equity.iloc[-1]),2),
            "total_return_pct":round(float((equity.iloc[-1]/initial_cash-1)*100),3),
            "max_drawdown_pct":round(float(dd.min()*100),3),"bars_tested":len(df),
            "note":"Simplified long-only backtest. Add spread, slippage, corporate actions and out-of-sample testing."}
