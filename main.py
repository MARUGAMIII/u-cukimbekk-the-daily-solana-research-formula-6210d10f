"""Daily Solana research formula entry.

Rationale: a fixed pre-market UTC run plus 15-minute deltas keeps the
brief daily without missing intraday breaks, over the top-200 tokens by
liquidity. Named sources cover whales, price, liquidity, protocol
TVL/fees, perp funding and social data, so no single feed can invent a
signal, and a 30-day z-rank decides which signals survive the daily
cap. Alerts need two independent triggers (a lone liquidity collapse
or depeg still pages), the LLM brief must cite its
evidence, and suppression plus fail-loud reliability rules keep the
output to at most five trustworthy alerts a day.
"""

import os

# The entry is built from labelled sections so each part of the formula
# (schedule, sources, filters, triggers, brief, routing, reliability)
# can be reviewed and revised on its own. Joined, they form one line.
SECTIONS = (
    # Schedule, pipeline and the token universe (top 200 by liquidity,
    # so thin tokens cannot dominate the brief).
    "05:45UTC daily + 15m deltas,Prefect->DuckDB,top-200 liq. ",
    # Named data sources.
    "Helius whales,Pyth SOL/USD,"
    "Jupiter/Birdeye price/liq,DefiLlama TVL/fees,Binance funding/OI,LunarCrush. ",
    # Cleaning, statistical baseline and ranking, so the daily alert
    # cap keeps the strongest signals instead of the earliest ones.
    "Dedupe,MEV/wash out,liq>=$500k,30d z-rank. ",
    # Two-signal trigger rule, with a solo page for a liquidity
    # collapse or a stablecoin depeg.
    "Fire >=2: price+-5%/24h,vol>=3x,"
    "whale>=$250k,liq<=-20%,TVL<=-10%,funding>=0.05%/8h,holders+-10%,fees>=2x; "
    "solo P1 liq<=-40%/depeg. ",
    # Cited brief; uncited claims are blocked.
    "LLM cited brief: cause/proof/invalidation/watchlist; block uncited. ",
    # Alert routing and suppression.
    "P1 Telegram+PagerDuty,P2 Slack, digest; "
    "hash dedup,6h cooldown,hysteresis,<=5/day. ",
    # Reliability handling and the feedback loop.
    "Retries/token-bucket,STALE cache,breaker,dead-letter,cost cap,fail-loud; "
    "24h labels,weekly retune; quiet=digest.",
)

ENTRY = "".join(SECTIONS)

MAX_CHARS = 600


def validate(entry):
    """Fail loudly if the entry ever breaks the competition format."""
    if not entry.isascii():
        raise ValueError("entry must be pure ASCII")
    if "\n" in entry:
        raise ValueError("entry must be a single line")
    if len(entry) > MAX_CHARS:
        raise ValueError("entry exceeds the character limit")


def write_entry(entry, path="/output/entry.txt"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(entry)


def main():
    validate(ENTRY)
    write_entry(ENTRY)


if __name__ == "__main__":
    main()
