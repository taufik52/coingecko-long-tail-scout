# Long Tail Builder Kit — notes (read 8 Dec 2026, text only)

Source: https://faint-thicket-5vqq.here.now/KIT.md and
https://faint-thicket-5vqq.here.now/start/index.html. No code from the kit
was run, cloned or installed.

## Hackathon facts

- Long Tail, CoinGecko API × Superteam. Build window 1–15 Dec 2026,
  submissions close 15 Dec 23:59 UTC (16 Dec 06:59 WIB), winners 22 Dec.
- Four tracks: Consumer Apps, AI Agents, Trading & Financial Markets,
  Analytics/Data & Media. This project: **AI Agents**.
- Free Analyst key until 31 Dec via access form (asks for Earn profile).
- Base URL (pro): `https://pro-api.coingecko.com/api/v3`,
  header `x-cg-pro-api-key`. SDKs: TS `@coingecko/coingecko-typescript`,
  Python `coingecko-sdk`. (This project uses stdlib urllib instead.)

## Solana essentials from the kit

- Network ID `solana`; wSOL `So11111111111111111111111111111111111111112`.
- Megafilter `no_honeypot` NOT supported on Solana — use
  `checks=good_gt_score` + token info mint/freeze authority + holders.
- Top traders (Beta) only for tokens created after 1 Sep 2023.

## Endpoints the kit lists for Solana builds

new_pools / trending_pools, token info, token (+top_pools), token_price,
megafilter (Analyst+), OHLCV, trades (Paid), top_holders / holders_chart
(Analyst+), top_traders (Analyst+), wallet PnL/trades/balances/transfers
(Analyst+), simple price, coins/markets, market_chart, search/trending,
news/insights (Analyst+).

## Reference recipes (learn from, do NOT resubmit)

- market-agent (AI Agents): news/insights/movers tied to wallet holdings.
- trading-screener (Trading): megafilter → token info → top holders/traders
  → signal score + Buy/Watch/Avoid. Paper only. Closest to this project,
  but this project is a **new-pool** scout (age-first, pool-level data)
  with a daily Markdown brief as its product, not a trading screener.

## Rules affecting this code

- CoinGecko data must be core; project must use Solana (onchain data here).
- Working build only; built during the hackathon.
- README: setup steps, env.example, "How CoinGecko API is used",
  "How Solana is used", 2–4 screenshots.
- Attribute CoinGecko data wherever shown.
- Computed scores/labels are ours, not CoinGecko fields — say so.
- Never commit API keys.
