"""Safe strategy promotion workflow: proposals cannot self-deploy."""
from datetime import datetime, timezone
from uuid import uuid4

class StrategyEvolution:
    def __init__(self): self.proposals=[]
    def propose(self,name,changes,reason):
        item={"id":str(uuid4()),"name":name,"changes":changes,"reason":reason,
          "status":"proposed","created_at":datetime.now(timezone.utc).isoformat(),
          "backtest_passed":False,"walk_forward_passed":False,"human_approved":False}
        self.proposals.append(item); return item
    def evaluate(self,proposal_id,backtest_passed,walk_forward_passed,human_approved=False):
        item=next((p for p in self.proposals if p["id"]==proposal_id),None)
        if not item: raise KeyError("Proposal not found")
        item.update(backtest_passed=bool(backtest_passed),walk_forward_passed=bool(walk_forward_passed),human_approved=bool(human_approved))
        item["status"]="eligible_for_manual_review" if all((item["backtest_passed"],item["walk_forward_passed"],item["human_approved"])) else "not_approved"
        return item

evolution=StrategyEvolution()
