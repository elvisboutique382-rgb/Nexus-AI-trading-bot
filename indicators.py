import numpy as np
import pandas as pd

def enrich(bars: list[dict]) -> dict:
    df = pd.DataFrame(bars)
    close, high, low = df.close.astype(float), df.high.astype(float), df.low.astype(float)
    volume = df.volume.astype(float)
    fast = close.ewm(span=12, adjust=False).mean()
    slow = close.ewm(span=26, adjust=False).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - 100 / (1 + rs)
    tr = pd.concat([high-low, (high-close.shift()).abs(), (low-close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1/14, adjust=False).mean()
    macd = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    vz = (volume-volume.rolling(30).mean()) / volume.rolling(30).std().replace(0, np.nan)
    return {
        "last_price": float(close.iloc[-1]), "ema_fast": float(fast.iloc[-1]),
        "ema_slow": float(slow.iloc[-1]),
        "rsi_14": None if np.isnan(rsi.iloc[-1]) else float(rsi.iloc[-1]),
        "atr_14": None if np.isnan(atr.iloc[-1]) else float(atr.iloc[-1]),
        "macd": float(macd.iloc[-1]), "macd_signal": float(macd_signal.iloc[-1]),
        "volume_zscore": None if np.isnan(vz.iloc[-1]) else float(vz.iloc[-1]),
        "bars": len(df)
    }
