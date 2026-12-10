"""Render a screening run as a daily brief in Markdown.

Ready to paste into Telegram/Discord. Every figure links back to its
source (GeckoTerminal pool/token page). Scores and verdicts are computed
by this project, not by CoinGecko.
"""

from __future__ import annotations

from datetime import datetime, timezone

GECKO_TERMINAL_POOL = "https://www.geckoterminal.com/solana/pools/{addr}"
GECKO_TERMINAL_TOKEN = "https://www.geckoterminal.com/solana/tokens/{addr}"


def _fmt_usd(value: float) -> str:
    if value >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"${value / 1_000:.1f}k"
    return f"${value:,.0f}"


def _row(item: dict) -> str:
    p = item["pool"]
    age = f"{p['age_min']:.0f}m" if p["age_min"] is not None else "?"
    return (
        f"| {p['name']} | {item['result']['score']} | "
        f"{_fmt_usd(p['liquidity_usd'])} | {_fmt_usd(p['volume_h24_usd'])} | "
        f"{p['unique_traders_h24']} | {age} | "
        f"[pool]({GECKO_TERMINAL_POOL.format(addr=p['pool_address'])}) |"
    )


def render_brief(items: list[dict], *, key_available: bool, generated_at=None) -> str:
    now = generated_at or datetime.now(timezone.utc)
    by_verdict = {"PASS": [], "WATCH": [], "AVOID": []}
    for item in items:
        by_verdict[item["result"]["verdict"]].append(item)

    lines = [
        f"# New-pool scout — daily brief ({now.strftime('%Y-%m-%d %H:%M UTC')})",
        "",
        f"Screened **{len(items)}** new Solana pools from the CoinGecko API. "
        f"**{len(by_verdict['PASS'])} PASS** · **{len(by_verdict['WATCH'])} WATCH** · "
        f"**{len(by_verdict['AVOID'])} AVOID**. Paper-only: no trades, no transactions.",
        "",
    ]
    if key_available:
        lines.append("Token authority + holder checks: **on** (Analyst key).")
    else:
        lines.append(
            "Token authority + holder checks: **off** — no API key in this run, "
            "so mint/freeze authority and holder concentration were NOT verified. "
            "Treat PASS as 'worth a closer look', not as 'safe'."
        )
    lines.append("")

    if by_verdict["PASS"]:
        lines += ["## PASS — worth a closer look", "",
                  "| Pool | Score | Liquidity | 24h vol | Traders | Age | Data |",
                  "|---|---|---|---|---|---|---|"]
        lines += [_row(i) for i in by_verdict["PASS"]]
        lines.append("")
        for item in by_verdict["PASS"]:
            p = item["pool"]
            lines.append(f"### {p['name']} — score {item['result']['score']}")
            lines.append(f"Pool: [{p['pool_address']}]"
                         f"({GECKO_TERMINAL_POOL.format(addr=p['pool_address'])}) · "
                         f"Token: [{p['base_mint']}]"
                         f"({GECKO_TERMINAL_TOKEN.format(addr=p['base_mint'])})")
            for reason in item["result"]["reasons"]:
                lines.append(f"- {reason}")
            lines.append("")

    if by_verdict["WATCH"]:
        lines += ["## WATCH — interesting but thin or noisy", "",
                  "| Pool | Score | Liquidity | 24h vol | Traders | Age | Data |",
                  "|---|---|---|---|---|---|---|"]
        lines += [_row(i) for i in by_verdict["WATCH"]]
        lines.append("")
        for item in by_verdict["WATCH"]:
            p = item["pool"]
            lines.append(f"### {p['name']} — score {item['result']['score']}")
            for reason in item["result"]["reasons"]:
                lines.append(f"- {reason}")
            lines.append("")

    lines += [f"## AVOID — {len(by_verdict['AVOID'])} pools",
              "Skipped: thin liquidity, dead volume, sell-only flow or spike patterns. "
              "Top reasons across the batch:"]
    from collections import Counter
    counter: Counter = Counter()
    for item in by_verdict["AVOID"]:
        for reason in item["result"]["reasons"]:
            # Age is informational, not a risk reason — keep it out of the summary.
            if reason.startswith("pool is "):
                continue
            counter[reason.split(" (")[0]] += 1
    for reason, count in counter.most_common(5):
        lines.append(f"- {reason} ×{count}")
    lines += [
        "",
        "---",
        "Data: CoinGecko API (api.coingecko.com). "
        "Scores and verdicts are computed by the New-pool scout project, "
        "not by CoinGecko. Paper-only research brief.",
    ]
    return "\n".join(lines) + "\n"
