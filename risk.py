from dataclasses import dataclass
from app.config import settings

@dataclass
class RiskDecision:
    approved: bool
    quantity: float
    risk_amount: float
    reasons: list[str]

def size_position(equity, entry, stop, risk_pct, daily_pnl=0, open_exposure_pct=0):
    reasons = []
    if min(equity, entry, stop) <= 0 or entry == stop:
        return RiskDecision(False, 0, 0, ["Invalid equity, entry or stop"])
    if risk_pct > settings.max_position_risk_pct:
        reasons.append(f"Risk exceeds configured cap ({settings.max_position_risk_pct}%)")
    if daily_pnl <= -(equity * settings.daily_loss_limit_pct / 100):
        reasons.append("Daily loss guard reached")
    if open_exposure_pct >= settings.max_portfolio_exposure_pct:
        reasons.append("Portfolio exposure cap reached")
    amount = equity * min(risk_pct, settings.max_position_risk_pct) / 100
    qty = amount / abs(entry-stop)
    return RiskDecision(not reasons, round(qty,8) if not reasons else 0, round(amount,2), reasons)

class KillSwitch:
    def __init__(self): self.active, self.reason = False, None
    def engage(self, reason="Manual emergency stop"): self.active, self.reason = True, reason
    def reset(self): self.active, self.reason = False, None

kill_switch = KillSwitch()
