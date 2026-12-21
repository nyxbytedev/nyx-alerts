import asyncio
from typing import Optional

from loguru import logger
from supabase import Client, create_client

from src.config import settings


_client: Optional[Client] = None


def _get_client() -> Optional[Client]:
    global _client
    if _client is not None:
        return _client
    if not settings.supabase_url or not settings.supabase_service_key:
        return None
    _client = create_client(settings.supabase_url, settings.supabase_service_key)
    return _client


def enabled() -> bool:
    return _get_client() is not None


async def add_subscriber(telegram_id: int, username: Optional[str], source: str) -> str:
    """Upsert subscriber + activate subscription. Returns 'added' | 'already' | 'error'."""
    client = _get_client()
    if client is None:
        return "error"

    def _work() -> str:
        try:
            client.table("subscribers").upsert(
                {"telegram_id": telegram_id, "username": username},
                on_conflict="telegram_id",
            ).execute()
            existing = (
                client.table("subscriptions")
                .select("id,active")
                .eq("telegram_id", telegram_id)
                .eq("source", source)
                .execute()
            )
            if existing.data:
                row = existing.data[0]
                if row.get("active"):
                    return "already"
                client.table("subscriptions").update({"active": True}).eq(
                    "id", row["id"]
                ).execute()
                return "added"
            client.table("subscriptions").insert(
                {"telegram_id": telegram_id, "source": source, "active": True}
            ).execute()
            return "added"
        except Exception as e:
            logger.error(f"add_subscriber failed: {e}")
            return "error"

    return await asyncio.to_thread(_work)


async def remove_subscriber(telegram_id: int, source: str) -> str:
    """Deactivate subscription. Returns 'removed' | 'not_subscribed' | 'error'."""
    client = _get_client()
    if client is None:
        return "error"

    def _work() -> str:
        try:
            res = (
                client.table("subscriptions")
                .select("id,active")
                .eq("telegram_id", telegram_id)
                .eq("source", source)
                .execute()
            )
            if not res.data or not res.data[0].get("active"):
                return "not_subscribed"
            client.table("subscriptions").update({"active": False}).eq(
                "id", res.data[0]["id"]
            ).execute()
            return "removed"
        except Exception as e:
            logger.error(f"remove_subscriber failed: {e}")
            return "error"

    return await asyncio.to_thread(_work)


async def list_active_subscribers(source: str) -> list[int]:
    client = _get_client()
    if client is None:
        return []

    def _work() -> list[int]:
        try:
            res = (
                client.table("subscriptions")
                .select("telegram_id")
                .eq("source", source)
                .eq("active", True)
                .execute()
            )
            return [row["telegram_id"] for row in (res.data or [])]
        except Exception as e:
            logger.error(f"list_active_subscribers failed: {e}")
            return []

    return await asyncio.to_thread(_work)


async def user_status(telegram_id: int) -> list[str]:
    client = _get_client()
    if client is None:
        return []

    def _work() -> list[str]:
        try:
            res = (
                client.table("subscriptions")
                .select("source")
                .eq("telegram_id", telegram_id)
                .eq("active", True)
                .execute()
            )
            return [row["source"] for row in (res.data or [])]
        except Exception as e:
            logger.error(f"user_status failed: {e}")
            return []

    return await asyncio.to_thread(_work)
