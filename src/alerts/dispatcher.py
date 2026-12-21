import asyncio

from aiogram import Bot
from aiogram.exceptions import TelegramRetryAfter
from loguru import logger

from src.alerts.formatters import format_pumpfun_token
from src.config import settings
from src.sources.pump_fun import stream_new_tokens


async def pumpfun_dispatcher(bot: Bot) -> None:
    """Stream new pump.fun tokens and broadcast to admin chats.

    v0.2 will replace the hard-coded admin chats with Supabase subscribers.
    """
    targets = settings.admin_ids
    if not targets:
        logger.warning("no TELEGRAM_ADMIN_IDS set; pump.fun alerts have no recipients")

    async for token in stream_new_tokens():
        if token.market_cap_sol * 150 < settings.pumpfun_min_marketcap_usd:
            continue
        text = format_pumpfun_token(token)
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
            except Exception as e:
                logger.error(f"send to {chat_id} failed: {e}")
