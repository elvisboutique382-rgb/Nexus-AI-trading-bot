def grid_levels(lower, upper, levels):
    if lower <= 0 or upper <= lower or levels < 2: raise ValueError("Require 0 < lower < upper and levels >= 2")
    step = (upper-lower)/(levels-1)
    return [round(lower+i*step,8) for i in range(levels)]

def dca_schedule(total_budget, purchases):
    if total_budget <= 0 or purchases < 1: raise ValueError("Budget and purchases must be positive")
    return [round(total_budget/purchases,2)]*purchases

STRATEGIES = [
    {"name":"EMA Trend","kind":"trend","description":"EMA crossover research template"},
    {"name":"RSI Mean Reversion","kind":"mean_reversion","description":"RSI research template"},
    {"name":"Volume Breakout","kind":"breakout","description":"Breakout with volume confirmation"},
    {"name":"Grid Simulator","kind":"grid","description":"Paper-only grid simulation"},
    {"name":"DCA Simulator","kind":"dca","description":"Scheduled paper accumulation"}
]
