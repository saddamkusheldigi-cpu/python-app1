# app/services/exchange_service.py

import ccxt


class ExchangeService:
    def __init__(self, exchange_name: str):
        config = {}
        if exchange_name == "binance":
            config["options"] = {
                "defaultType": "spot",
                "fetchMarkets": {"types": ["spot"]},
            }

        try:
            self.exchange = getattr(ccxt, exchange_name)(config)
        except AttributeError:
            raise ValueError("Invalid exchange")

        if exchange_name == "binance":
            self.exchange.urls["api"]["public"] = (
                "https://data-api.binance.vision/api/v3"
            )

    def get_ticker(self, symbol: str):
        return self.exchange.fetch_ticker(symbol)

    def get_ohlcv(
        self, symbol: str, timeframe="1h", limit=100
    ):
        return self.exchange.fetch_ohlcv(
            symbol, timeframe=timeframe, limit=limit
        )
