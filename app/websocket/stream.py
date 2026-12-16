# app/websocket/stream.py

import asyncio
import logging

import ccxt
from fastapi import WebSocket, WebSocketDisconnect

from app.services.exchange_service import ExchangeService

logger = logging.getLogger(__name__)


async def stream_prices(websocket: WebSocket, symbol: str, exchange: str):
    await websocket.accept()
    try:
        service = ExchangeService(exchange)
    except ValueError as exc:
        logger.warning("Invalid exchange requested for WebSocket: %s", exc)
        await websocket.send_json({"error": "Invalid exchange."})
        await websocket.close(code=1008)
        return

    while True:
        try:
            data = await asyncio.to_thread(service.get_ticker, symbol)
            await websocket.send_json(data)
        except WebSocketDisconnect:
            return
        except ccxt.NetworkError as exc:
            logger.warning("WebSocket ticker request failed; retrying: %s", exc)
            try:
                await websocket.send_json(
                    {"error": "Market data temporarily unavailable; retrying."}
                )
            except WebSocketDisconnect:
                return
            await asyncio.sleep(5)
            continue
        except ccxt.ExchangeError as exc:
            logger.warning("Exchange rejected WebSocket ticker request: %s", exc)
            await websocket.send_json(
                {"error": "The exchange rejected the market data request."}
            )
            await websocket.close(code=1011)
            return

        await asyncio.sleep(2)