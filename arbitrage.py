def estimate_spread_opportunity(buy_price,sell_price,quantity,buy_fee_pct,sell_fee_pct,slippage_pct,transfer_cost=0):
    if min(buy_price,sell_price,quantity) <= 0: raise ValueError("Prices and quantity must be positive")
    gross = (sell_price-buy_price)*quantity
    fees = buy_price*quantity*buy_fee_pct/100 + sell_price*quantity*sell_fee_pct/100
    slip = (buy_price*quantity+sell_price*quantity)*slippage_pct/100
    net = gross-fees-slip-transfer_cost
    return {"gross":round(gross,8),"fees":round(fees,8),"slippage_estimate":round(slip,8),
            "transfer_cost":transfer_cost,"estimated_net":round(net,8),"potentially_positive":net>0,
            "warning":"Estimate only; no order is placed. Liquidity, latency and fills can change."}
