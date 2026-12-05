"""Seven specialist agents; deterministic fallback keeps the platform usable offline."""
from dataclasses import dataclass, asdict
from typing import Any
from app.ai_providers import PROVIDERS, ProviderNotConfigured

@dataclass
class Opinion:
    agent: str
    direction: str
    rationale: str
    score: float
    source: str = "local_rules"

class Specialist:
    def __init__(self, name): self.name=name
    async def analyse(self, x: dict[str, Any]) -> Opinion:
        ef, es = x.get("ema_fast",0), x.get("ema_slow",0)
        macd, sig=x.get("macd",0),x.get("macd_signal",0)
        rsi=x.get("rsi_14")
        volume=x.get("volume_zscore") or 0
        if self.name == "technical": up,down=ef>es and macd>sig, ef<es and macd<sig
        elif self.name == "momentum": up,down=macd>sig and (rsi is None or rsi>=50),macd<sig and (rsi is None or rsi<=50)
        elif self.name == "mean_reversion": up,down=(rsi is not None and rsi<30),(rsi is not None and rsi>70)
        elif self.name == "volume_flow": up,down=volume>1 and x.get("last_price",0)>ef, volume>1 and x.get("last_price",0)<ef
        elif self.name == "trend_regime": up,down=ef>es*1.0001,ef<es*.9999
        elif self.name == "sentiment": up,down=False,False # no news/sentiment feed: never fabricate sentiment
        else: up,down=False,False # independent risk challenger defaults to neutral
        direction="bullish" if up and not down else "bearish" if down and not up else "neutral"
        score=.58 if direction!="neutral" else .5
        rationale={"sentiment":"No sentiment feed connected; abstaining.","risk_challenger":"Independent challenger: no trade approval without risk and data checks."}.get(self.name,"Rule-based market evidence; not a prediction of returns.")
        return Opinion(self.name,direction,rationale,score)

class AICouncil:
    def __init__(self): self.agents=[Specialist(n) for n in ("technical","momentum","mean_reversion","volume_flow","trend_regime","sentiment","risk_challenger")]
    async def decide(self, indicators, use_external=False):
        opinions=[await a.analyse(indicators) for a in self.agents]
        provider_opinions=[]
        if use_external:
            prompt="Act as an independent market analyst. Return JSON with direction (bullish, bearish, neutral), rationale and score from 0 to 1. Do not claim certainty or recommend execution."
            for name,provider in PROVIDERS.items():
                if provider.configured():
                    try:
                        result=await provider.analyse(prompt,{"indicators":indicators})
                        direction=result.get("direction","neutral")
                        if direction not in ("bullish","bearish","neutral"): direction="neutral"
                        provider_opinions.append({"agent":name,"direction":direction,"rationale":str(result.get("rationale",""))[:500],"score":max(0,min(1,float(result.get("score",.5)))),"source":"external_ai"})
                    except Exception as exc:
                        provider_opinions.append({"agent":name,"direction":"neutral","rationale":f"Provider unavailable: {type(exc).__name__}","score":.5,"source":"provider_error"})
        votes=[o.direction for o in opinions]
        votes += [o["direction"] for o in provider_opinions]
        bulls=votes.count("bullish"); bears=votes.count("bearish")
        direction="bullish" if bulls>=4 and bulls>bears else "bearish" if bears>=4 and bears>bulls else "neutral"
        return {"direction":direction,"agreement_score":round(max(bulls,bears)/max(1,len(votes)),3),"confidence_is_calibrated":False,
          "execution_approved":False,"agents_total":len(votes),"opinions":[asdict(o) for o in opinions]+provider_opinions,
          "warning":"Agreement is not a probability of profit. Signals are research-only; risk approval and paper testing are required."}

council=AICouncil()
