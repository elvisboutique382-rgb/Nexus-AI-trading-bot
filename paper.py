from datetime import datetime, timezone
from uuid import uuid4

class PaperBroker:
    def __init__(self): self.orders = []
    async def place_order(self, symbol, side, quantity, order_type="market", limit_price=None):
        item = {"id":str(uuid4()), "symbol":symbol.upper(), "side":side, "quantity":quantity,
                "order_type":order_type, "limit_price":limit_price, "status":"paper_submitted",
                "created_at":datetime.now(timezone.utc).isoformat(), "mode":"paper"}
        self.orders.append(item)
        return item

paper_broker = PaperBroker()
