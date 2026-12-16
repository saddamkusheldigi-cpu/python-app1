import ccxt
from fastapi.testclient import TestClient
from app.main import app
from app.api.routes.market import ExchangeService
from app.services.cache_service import ticker_cache
from app.websocket.stream import ExchangeService as WebSocketExchangeService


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


def test_binance_uses_spot_market_data_api(monkeypatch):
    config = {}

    class FakeExchange:
        urls = {"api": {"public": "https://api.binance.com/api/v3"}}

    def create_exchange(options):
        config.update(options)
        return FakeExchange()

    monkeypatch.setattr(ccxt, "binance", create_exchange)

    service = ExchangeService("binance")

    assert config["options"]["fetchMarkets"]["types"] == ["spot"]
    assert service.exchange.urls["api"]["public"] == (
        "https://data-api.binance.vision/api/v3"
    )


def test_websocket_stream_sends_ticker(monkeypatch):
    monkeypatch.setattr(
        WebSocketExchangeService,
        "get_ticker",
        lambda self, symbol: {"symbol": symbol, "last": 100},
    )

    with client.websocket_connect("/ws?symbol=BTC%2FUSDT") as websocket:
        message = websocket.receive_json()

    assert message == {"symbol": "BTC/USDT", "last": 100}


def test_websocket_reports_exchange_network_error(monkeypatch):
    def raise_timeout(self, symbol):
        raise ccxt.RequestTimeout("test timeout")

    monkeypatch.setattr(WebSocketExchangeService, "get_ticker", raise_timeout)

    with client.websocket_connect("/ws?symbol=BTC%2FUSDT") as websocket:
        message = websocket.receive_json()

    assert message == {
        "error": "Market data temporarily unavailable; retrying."
    }
