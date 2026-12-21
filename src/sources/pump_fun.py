import asyncio
import json
from collections.abc import AsyncIterator
from dataclasses import dataclass

import websockets
from loguru import logger
from tenacity import retry, wait_exponential


PUMPPORTAL_WS = "wss://pumpportal.fun/api/data"


@dataclass(slots=True, frozen=True)
class PumpFunToken:
    mint: str
    name: str
    symbol: str
    creator: str
    market_cap_sol: float
    initial_buy_sol: float
    uri: str


@retry(wait=wait_exponential(multiplier=1, min=2, max=30))
async def stream_new_tokens() -> AsyncIterator[PumpFunToken]:
    """Yield every new token minted on pump.fun in real time."""
    logger.info("connecting to PumpPortal websocket")
    async with websockets.connect(PUMPPORTAL_WS, ping_interval=20) as ws:
        await ws.send(json.dumps({"method": "subscribeNewToken"}))
        logger.info("subscribed to new token stream")
        async for raw in ws:
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if data.get("txType") != "create":
                continue
            yield PumpFunToken(
                mint=data.get("mint", ""),
                name=data.get("name", ""),
                symbol=data.get("symbol", ""),
                creator=data.get("traderPublicKey", ""),
                market_cap_sol=float(data.get("marketCapSol", 0) or 0),
                initial_buy_sol=float(data.get("solAmount", 0) or 0),
                uri=data.get("uri", ""),
            )


async def _demo() -> None:
    async for token in stream_new_tokens():
        logger.info(f"{token.symbol} · {token.name} · mcap {token.market_cap_sol:.2f} SOL")


if __name__ == "__main__":
    asyncio.run(_demo())
