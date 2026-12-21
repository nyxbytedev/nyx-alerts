import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from loguru import logger

from src.alerts.dispatcher import pumpfun_dispatcher
from src.bot.handlers import router
from src.config import settings


async def main() -> None:
    logger.info("Nyx Alerts starting")
    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode="HTML"),
    )
    dp = Dispatcher()
    dp.include_router(router)

    polling = asyncio.create_task(dp.start_polling(bot, handle_signals=False))
    alerts = asyncio.create_task(pumpfun_dispatcher(bot))

    try:
        await asyncio.gather(polling, alerts)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
