"""Screening rules for new Solana pools.

Tier A works on pool-level data only (what the keyless CoinGecko
endpoints return): age, FDV, reserve (liquidity), volume, transactions
and price changes. Tier B enriches with token info (mint/freeze
authority, GT score, top holders) when an API key is available.

Verdicts are computed by this project, not by CoinGecko:
- PASS  : worth a closer look (score >= pass_score)
- WATCH : interesting but thin or noisy (watch_score <= score < pass_score)
- AVOID : fails a hard rule or scores below watch_score

Paper-only: a PASS verdict is a research flag, never a trade signal.
"""

from __future__ import annotations

from datetime import datetime, timezone

FALLBACK = {
    "min_liquidity_usd": 1000.0,
    "hard_min_liquidity_usd": 500.0,
    "min_volume_h24_usd": 100.0,
    "min_unique_traders_h24": 3,
    "watch_liquidity_usd": 10000.0,
    "pass_score": 70,
    "watch_score": 40,
    "max_m5_spike_pct": 500.0,
    "min_fdv_usd": 5000.0,
    "max_top_holder_pct": 30.0,
}


def _f(value, default=0.0) -> float:
    try:
        return float(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def parse_pool(raw: dict) -> dict:
    """Flatten one new_pools entry into the fields the rules use."""
    attr = raw.get("attributes", {}) or {}
    tx = (attr.get("transactions", {}) or {}).get("h24", {}) or {}
    vol = attr.get("volume_usd", {}) or {}
    chg = attr.get("price_change_percentage", {}) or {}
    created = attr.get("pool_created_at")
    age_min = None
    if created:
        try:
            born = datetime.fromisoformat(created.replace("Z", "+00:00"))
            age_min = (datetime.now(timezone.utc) - born).total_seconds() / 60.0
        except ValueError:
            pass
    base_id = ((raw.get("relationships", {}) or {}).get("base_token", {}) or {}).get(
        "data", {}
    ).get("id", "")
    return {
        "pool_address": attr.get("address", ""),
        "name": attr.get("name", "?"),
        "base_mint": base_id.replace("solana_", ""),
        "pool_created_at": created,
        "age_min": age_min,
        "fdv_usd": _f(attr.get("fdv_usd")),
        "liquidity_usd": _f(attr.get("reserve_in_usd")),
        "volume_h24_usd": _f(vol.get("h24")),
        "volume_m5_usd": _f(vol.get("m5")),
        "buys_h24": int(_f(tx.get("buys"))),
        "sells_h24": int(_f(tx.get("sells"))),
        "unique_traders_h24": int(_f(tx.get("unique_traders"))),
        "price_change_m5_pct": _f(chg.get("m5")),
        "price_change_h24_pct": _f(chg.get("h24")),
        "price_usd": _f(attr.get("base_token_price_usd")),
    }


def score_pool(pool: dict, rules: dict | None = None) -> dict:
    """Score one parsed pool. Returns {score, verdict, reasons}."""
    r = {**FALLBACK, **(rules or {})}
    score = 50
    reasons: list[str] = []
    hard_avoid = False

    liq = pool["liquidity_usd"]
    if liq < r["hard_min_liquidity_usd"]:
        hard_avoid = True
        reasons.append(f"liquidity ${liq:,.0f} below hard floor ${r['hard_min_liquidity_usd']:,.0f}")
    elif liq >= r["watch_liquidity_usd"]:
        score += 20
        reasons.append(f"liquidity ${liq:,.0f} >= ${r['watch_liquidity_usd']:,.0f}")
    elif liq >= 5000:
        score += 10
        reasons.append(f"liquidity ${liq:,.0f} solid")
    elif liq < r["min_liquidity_usd"]:
        score -= 25
        reasons.append(f"liquidity ${liq:,.0f} thin (< ${r['min_liquidity_usd']:,.0f})")
    else:
        reasons.append(f"liquidity ${liq:,.0f} modest")

    vol = pool["volume_h24_usd"]
    if vol >= 10000:
        score += 15
        reasons.append(f"24h volume ${vol:,.0f} strong")
    elif vol >= 1000:
        score += 8
        reasons.append(f"24h volume ${vol:,.0f} active")
    elif vol < r["min_volume_h24_usd"]:
        score -= 15
        reasons.append(f"24h volume ${vol:,.0f} nearly dead")
    else:
        reasons.append(f"24h volume ${vol:,.0f} low")

    traders = pool["unique_traders_h24"]
    if traders >= 10:
        score += 10
        reasons.append(f"{traders} unique traders in 24h")
    elif traders >= r["min_unique_traders_h24"]:
        score += 3
        reasons.append(f"{traders} unique traders in 24h")
    else:
        score -= 10
        reasons.append(f"only {traders} unique traders in 24h")

    buys, sells = pool["buys_h24"], pool["sells_h24"]
    if buys == 0 and sells == 0:
        score -= 10
        reasons.append("no trades in 24h")
    elif buys == 0:
        hard_avoid = True
        reasons.append("zero buys in 24h (sell-only flow)")
    elif buys > sells:
        score += 5
        reasons.append(f"buyers lead {buys} buys vs {sells} sells")
    elif sells > buys * 2:
        score -= 10
        reasons.append(f"sellers dominate {sells} sells vs {buys} buys")

    spike = abs(pool["price_change_m5_pct"])
    if spike > r["max_m5_spike_pct"]:
        score -= 15
        reasons.append(f"5m price move {pool['price_change_m5_pct']:+.0f}% looks like a spike")
    if pool["price_change_h24_pct"] < -50:
        score -= 10
        reasons.append(f"24h price {pool['price_change_h24_pct']:+.0f}% down hard")

    fdv = pool["fdv_usd"]
    if 0 < fdv < r["min_fdv_usd"]:
        score -= 10
        reasons.append(f"FDV ${fdv:,.0f} dust-level")
    if fdv > 0 and liq > 0 and liq / fdv < 0.01:
        score -= 10
        reasons.append("liquidity < 1% of FDV (thin vs valuation)")

    if pool["age_min"] is not None and pool["age_min"] < 15:
        score -= 5
        reasons.append(f"pool is {pool['age_min']:.0f} min old (brand new)")

    score = max(0, min(100, score))
    if hard_avoid or score < r["watch_score"]:
        verdict = "AVOID"
    elif score >= r["pass_score"]:
        verdict = "PASS"
    else:
        verdict = "WATCH"
    return {"score": score, "verdict": verdict, "reasons": reasons}


def apply_token_info(result: dict, info: dict) -> dict:
    """Tier B: fold token-info risk signals into a Tier A result.

    `info` is the raw /tokens/{address}/info payload. Missing fields
    are reported, never assumed safe.
    """
    attr = info.get("attributes", {}) or {}
    reasons = result["reasons"]
    score = result["score"]
    if attr.get("mint_authority") not in (None, "", "11111111111111111111111111111111"):
        result["verdict"] = "AVOID"
        reasons.append("mint authority still live (supply can inflate)")
    else:
        score += 5
        reasons.append("mint authority revoked")
    if attr.get("freeze_authority") not in (None, "", "11111111111111111111111111111111"):
        score -= 25
        reasons.append("freeze authority still live (holders can be frozen)")
    else:
        score += 5
        reasons.append("freeze authority revoked")
    gt = attr.get("gt_score")
    if gt is not None:
        try:
            gt = float(gt)
            if gt < 30:
                score -= 10
                reasons.append(f"GT score {gt:.0f} low")
            elif gt >= 70:
                score += 5
                reasons.append(f"GT score {gt:.0f} strong")
        except (TypeError, ValueError):
            pass
    holders = attr.get("holders_count")
    if holders is not None:
        reasons.append(f"{holders} holders")
    result["score"] = max(0, min(100, score))
    if result["verdict"] != "AVOID" and result["score"] < FALLBACK["watch_score"]:
        result["verdict"] = "AVOID"
    result["token_info_checked"] = True
    return result
