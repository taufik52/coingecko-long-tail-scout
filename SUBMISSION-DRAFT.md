# Superteam Earn submission — DRAFT (ready to paste)

Hackathon: **Long Tail: a CoinGecko API × Superteam hackathon on Solana**
Track: **AI Agents** · Deadline: **15 Dec 2026, 23:59 UTC (16 Dec 2026, 06:59 WIB)**
Submit at: https://superteam.fun/earn/hackathon/long-tail

> Status 10 Dec 2026 ~11:00 WIB: everything below is ready. The final
> submit click needs Cipoz's logged-in Superteam account — the agent
> cannot submit on his behalf.

## Title

New-pool scout — a daily brief on new Solana pools

## Description (paste into the submission form)

New Solana pools appear every minute, and most of them are thin, dead, or
sell-only. New-pool scout screens the newest Solana pools through the
CoinGecko API, scores each one on liquidity, 24h volume, trader count,
buy/sell balance, price spikes and FDV vs liquidity, and writes a short
daily Markdown brief — PASS / WATCH / AVOID, with a reason for every call
and a link to the underlying pool data. Ready to paste into Telegram or
Discord.

With the free Analyst key (Tier B), it also checks mint authority, freeze
authority, GT score and holder count per token, and flips a risky pool to
AVOID when the mint authority is still live.

Paper-only: it reads market data and writes a brief. No wallet, no
signing, no transactions, no trades. Scores and verdicts are computed by
this project, not by CoinGecko.

Live verification (10 Dec 2026): 24 pools screened, 2 PASS, 6 WATCH,
16 AVOID, authority checks on. Unit tests 6/6 pass, no network needed.
Built in Python, stdlib only — no dependencies.

## Links

- Repo (public): https://github.com/taufik52/coingecko-long-tail-scout
- Demo video (70 s): `video/demo.mp4` in the repo — **needs uploading to
  YouTube or Loom first; paste the public link here before submitting.**
- Screenshots: `screenshots/shot-1-terminal.png`,
  `screenshots/shot-2-brief.png`, `screenshots/shot-3-avoid.png`
  (also embedded in the repo README).

## How CoinGecko API is used

- `GET /onchain/networks/solana/new_pools` — discovery feed: pool age,
  FDV, reserve (liquidity), volume, transactions, price changes.
- `GET /onchain/networks/solana/tokens/{address}/info` (Tier B, key
  required) — mint authority, freeze authority, GT score, holder count.
- `GET /onchain/networks/solana/tokens/{address}/top_holders`
  (Tier B, key required) — holder concentration.
- All data attributed to the CoinGecko API in the brief, with a link to
  the GeckoTerminal pool/token page for every figure.

## How Solana is used

All screened assets are Solana onchain pools (network id `solana`, quote
token SOL / wSOL `So11111111111111111111111111111111111111112`). Pool
addresses, token mints, reserves and volumes are Solana onchain data
served by the CoinGecko onchain API. No wallet connection is needed
because the agent never transacts — it only reads onchain data.

## Submission checklist

- [x] Analyst key in `.env` (never committed; `.gitignore` covers `.env`)
- [x] Tier B re-run verified live (24 pools, 2 PASS / 6 WATCH / 16 AVOID)
- [x] Unit tests 6/6 pass
- [x] 3 screenshots (terminal run, brief PASS, brief WATCH+AVOID)
- [x] Demo video ≤ 3 min (70 s, `video/demo.mp4`)
- [x] Public GitHub repo with README (setup, env.example, API usage,
      Solana usage, screenshots)
- [ ] Upload demo video to YouTube/Loom and paste the link above
- [ ] Submit on Superteam Earn (Cipoz, logged in) before 16 Dec 06:59 WIB
