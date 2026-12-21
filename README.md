# Nyx Alerts

Telegram bot that pings you when something interesting happens on-chain:
- new tokens on pump.fun (Solana)
- whale moves on Solana and Ethereum
- gas spikes and launch windows

Free tier: 1 subscription, delayed alerts.
Premium: unlimited subscriptions, instant alerts, custom filters.

Built in public by [@nyxbytedev](https://x.com/nyxbytedev).

## Stack
- Python 3.11, aiogram 3
- Supabase (Postgres)
- Helius / Birdeye / PumpPortal / Etherscan
- Docker, Fly.io

## Quickstart

```bash
cp .env.example .env
# fill TELEGRAM_BOT_TOKEN, SUPABASE_URL, SUPABASE_KEY, HELIUS_API_KEY, etc.
pip install -r requirements.txt
python -m src.main
```

## Deploy

```bash
fly launch
fly secrets set $(cat .env | xargs)
fly deploy
```

## Roadmap
- v0.1: pump.fun new token stream to Telegram
- v0.2: user subscriptions in Supabase, /sub /unsub commands
- v0.3: Solana whale tracker (Helius webhooks)
- v0.4: Ethereum whale tracker + gas spikes
- v0.5: premium tier, Stripe + crypto payments
- v1.0: $NYX token holder access
