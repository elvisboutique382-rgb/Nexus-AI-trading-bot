from abc import ABC, abstractmethod

class BrokerAdapter(ABC):
    name = "abstract"
    @abstractmethod
    async def place_order(self, symbol, side, quantity, **kwargs):
        raise NotImplementedError

class ExchangeAdapter(BrokerAdapter):
    # Implement only against official provider APIs, testnet first.
    pass
