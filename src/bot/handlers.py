from aiogram import Router, types
from aiogram.filters import Command, CommandStart

from src.config import settings
from src.db import subscribers as subs


router = Router()


SUPPORTED_SOURCES = {"pumpfun"}
DEFAULT_SOURCE = "pumpfun"


WELCOME = (
    "<b>Nyx Alerts</b>\n\n"
    "On-chain signals delivered to your Telegram:\n"
    "• new tokens on pump.fun (Solana)\n"
    "• whale moves on Solana and Ethereum (soon)\n"
    "• gas spikes and launch windows (soon)\n\n"
    "Commands:\n"
    "/sub — subscribe to new pump.fun tokens\n"
    "/unsub — stop pump.fun alerts\n"
    "/status — your active subscriptions\n"
    "/help — this message\n\n"
    "Built in public by @nyxbytedev · linktr.ee/nyxbyted"
)


def _parse_source(message: types.Message) -> str:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        return DEFAULT_SOURCE
    arg = parts[1].strip().lower()
    return arg if arg in SUPPORTED_SOURCES else DEFAULT_SOURCE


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
    if not message.from_user:
        return
    if not subs.enabled():
        await message.answer("storage offline — try again in a few minutes")
        return
    source = _parse_source(message)
    result = await subs.add_subscriber(
        message.from_user.id, message.from_user.username, source
    )
    if result == "added":
        await message.answer(f"subscribed to <b>{source}</b> ✅", parse_mode="HTML")
    elif result == "already":
        await message.answer(f"already subscribed to <b>{source}</b>", parse_mode="HTML")
    else:
        await message.answer("storage error — try again")


@router.message(Command("unsub"))
async def cmd_unsub(message: types.Message) -> None:
    if not message.from_user:
        return
    if not subs.enabled():
        await message.answer("storage offline — try again in a few minutes")
        return
    source = _parse_source(message)
    result = await subs.remove_subscriber(message.from_user.id, source)
    if result == "removed":
        await message.answer(f"unsubscribed from <b>{source}</b>", parse_mode="HTML")
    elif result == "not_subscribed":
        await message.answer(f"you were not subscribed to <b>{source}</b>", parse_mode="HTML")
    else:
        await message.answer("storage error — try again")


@router.message(Command("status"))
async def cmd_status(message: types.Message) -> None:
    if not message.from_user:
        return
    is_admin = message.from_user.id in settings.admin_ids
    tag = " · admin" if is_admin else ""
    if not subs.enabled():
        await message.answer(f"storage offline{tag}")
        return
    active = await subs.user_status(message.from_user.id)
    if not active:
        await message.answer(f"no active subscriptions{tag}\nuse /sub to start")
        return
    lines = "\n".join(f"• {s}" for s in active)
    await message.answer(f"<b>active subscriptions</b>{tag}\n{lines}", parse_mode="HTML")
