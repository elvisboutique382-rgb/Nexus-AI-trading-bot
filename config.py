import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "NEXUS AI")
    environment: str = os.getenv("ENVIRONMENT", "development")
    daily_loss_limit_pct: float = float(os.getenv("DAILY_LOSS_LIMIT_PCT", "1.0"))
    max_position_risk_pct: float = float(os.getenv("MAX_POSITION_RISK_PCT", "0.25"))
    max_portfolio_exposure_pct: float = float(os.getenv("MAX_PORTFOLIO_EXPOSURE_PCT", "20"))

settings = Settings()
