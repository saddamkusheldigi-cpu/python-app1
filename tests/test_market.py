from fastapi.testclient import TestClient
from app.main import app
from app.api.routes.market import ExchangeService
from app.services.cache_service import ticker_cache

client = TestClient(app)

def test_ticker_uses_exchange_service(monkeypatch):
    ticker_cache.clear()
    monkeypatch.setattr(
        ExchangeService,
        "get_ticker",
        lambda self, symbol: {"symbol": symbol, "last": 100},
    )

    response = client.get("/ticker?symbol=BTC/USDT")

    assert response.status_code == 200
    assert response.json() == {
        "source": "api",
        "data": {"symbol": "BTC/USDT", "last": 100},
    }