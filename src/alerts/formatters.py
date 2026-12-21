from src.sources.pump_fun import PumpFunToken


def format_pumpfun_token(token: PumpFunToken) -> str:
    pump_url = f"https://pump.fun/{token.mint}"
    dex_url = f"https://dexscreener.com/solana/{token.mint}"
    birdeye_url = f"https://birdeye.so/token/{token.mint}?chain=solana"

    return (
        f"🟣 <b>New on pump.fun</b>\n"
        f"<b>{token.symbol}</b> · {token.name}\n\n"
        f"mcap: <b>{token.market_cap_sol:.2f} SOL</b>\n"
        f"initial buy: {token.initial_buy_sol:.3f} SOL\n\n"
        f"<a href='{pump_url}'>pump.fun</a> · "
        f"<a href='{dex_url}'>dexscreener</a> · "
        f"<a href='{birdeye_url}'>birdeye</a>\n"
        f"<code>{token.mint}</code>"
    )
