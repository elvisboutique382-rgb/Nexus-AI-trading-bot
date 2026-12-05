"""Ranks observable market moves; it does not infer executable arbitrage."""
from app.market_data import market_registry

def scan_radar(min_abs_change_pct:float=1.0, limit:int=25):
    if min_abs_change_pct<0 or not 1<=limit<=100: raise ValueError("Invalid radar filters")
    rows=[]
    for item in market_registry.list():
        magnitude=abs(item.change_pct)
        if magnitude>=min_abs_change_pct:
            rows.append({"symbol":item.symbol,"asset_class":item.asset_class,"price":item.price,
              "change_pct":item.change_pct,"volume":item.volume,"source":item.source,
              "radar_score":round(min(100,magnitude*8 + min(item.volume,1_000_000)/100_000),2),
              "direction":"upward" if item.change_pct>0 else "downward" if item.change_pct<0 else "flat",
              "execution_ready":False})
    return sorted(rows,key=lambda x:x["radar_score"],reverse=True)[:limit]
