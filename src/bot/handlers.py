from aiogram import Router, types
from aiogram.filters import Command, CommandStart

from src.config import settings


router = Router()


WELCOME = (
    "<b>Nyx Alerts</b>\n\n"
    "On-chain signals delivered to your Telegram:\n"
    "• new tokens on pump.fun (Solana)\n"
    "• whale moves on Solana and Ethereum\n"
    "• gas spikes and launch windows\n\n"
    "Commands:\n"
    "/sub pumpfun — subscribe to new pump.fun tokens\n"
    "/unsub pumpfun — stop pump.fun alerts\n"
    "/status — your active subscriptions\n"
    "/help — this message\n\n"
    "Built in public by @nyxbytedev · linktr.ee/nyxbyted"
)


@router.message(CommandStart())
async def cmd_start(message: types.Message) -> None:
    await message.answer(WELCOME, parse_mode="HTML", disable_web_page_preview=True)


@router.message(Command("help"))
async def cmd_help(message: types.Message) -> None:
    await message.answer(WELCOME, parse_mode="HTML", disable_web_page_preview=True)


@router.message(Command("ping"))
async def cmd_ping(message: types.Message) -> None:
    await message.answer("pong")


@router.message(Command("sub"))
async def cmd_sub(message: types.Message) -> None:
    await message.answer(
        "Subscription storage ships in v0.2. For now you will receive every new "
        "pump.fun token above the threshold."
    )


@router.message(Command("unsub"))
async def cmd_unsub(message: types.Message) -> None:
    await message.answer("Unsubscribe ships in v0.2.")


@router.message(Command("status"))
async def cmd_status(message: types.Message) -> None:
    is_admin = message.from_user and message.from_user.id in settings.admin_ids
    tag = " · admin" if is_admin else ""
    await message.answer(f"active · pump.fun stream on{tag}")
