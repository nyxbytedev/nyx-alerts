import asyncio
import time

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter
from loguru import logger

from src.alerts.formatters import format_pumpfun_token
from src.config import settings
from src.db import subscribers as subs
from src.sources.pump_fun import stream_new_tokens


SUBS_CACHE_TTL = 30  # seconds


class _SubsCache:
    def __init__(self, source: str) -> None:
        self.source = source
        self._ids: set[int] = set()
        self._expires_at: float = 0.0

    async def get(self) -> set[int]:
        now = time.monotonic()
        if now >= self._expires_at:
            if subs.enabled():
                ids = await subs.list_active_subscribers(self.source)
                self._ids = set(ids)
            else:
                self._ids = set()
            self._expires_at = now + SUBS_CACHE_TTL
        return self._ids | settings.admin_ids


async def pumpfun_dispatcher(bot: Bot) -> None:
    """Stream new pump.fun tokens and broadcast to active subscribers + admins."""
    cache = _SubsCache("pumpfun")

    if not subs.enabled():
        logger.warning("Supabase not configured; broadcasting only to admin ids")

    async for token in stream_new_tokens():
        if token.market_cap_sol * 150 < settings.pumpfun_min_marketcap_usd:
            continue
        text = format_pumpfun_token(token)
        targets = await cache.get()
        if not targets:
            logger.warning("no recipients for pump.fun alert")
            continue
        for chat_id in targets:
            try:
                await bot.send_message(
                    chat_id,
                    text,
                    parse_mode="HTML",
                    disable_web_page_preview=True,
                )
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after)
            except TelegramForbiddenError:
                logger.info(f"chat {chat_id} blocked bot; deactivating sub")
                try:
                    await subs.remove_subscriber(chat_id, "pumpfun")
                except Exception:
                    pass
            except Exception as e:
                logger.error(f"send to {chat_id} failed: {e}")
