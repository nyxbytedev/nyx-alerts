from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    telegram_bot_token: str
    telegram_admin_ids: str = ""

    supabase_url: str = ""
    supabase_service_key: str = ""

    helius_api_key: str = ""
    birdeye_api_key: str = ""
    etherscan_api_key: str = ""

    pumpfun_min_liquidity_usd: float = 5000
    pumpfun_min_marketcap_usd: float = 10000

    log_level: str = "INFO"

    @property
    def admin_ids(self) -> set[int]:
        if not self.telegram_admin_ids:
            return set()
        return {int(x.strip()) for x in self.telegram_admin_ids.split(",") if x.strip()}


settings = Settings()
