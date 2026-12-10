# New-pool scout — a daily brief on new Solana pools

An AI-agent-style scout for the **CoinGecko Long Tail hackathon**
(AI Agents track, Superteam Earn). It screens newly created Solana pools
through the CoinGecko API, flags the risky ones, and writes a short daily
brief in Markdown — ready to paste into Telegram or Discord.

**Paper-only:** it reads market data and writes a brief. No wallet, no
signing, no transactions, no trades.

## What it does

1. Fetches the newest Solana pools (`/onchain/networks/solana/new_pools`).
2. Scores each pool on liquidity, 24h volume, trader count, buy/sell
   balance, price spikes and FDV vs liquidity.
3. With an API key (Tier B), it also checks mint authority, freeze
   authority, GT score and holder count per token, and can flip a verdict
   to AVOID.
4. Writes a brief: PASS / WATCH / AVOID with a reason for every call and
   a link to the underlying pool data.

Verdicts are **research flags**, not trade signals. Scores and verdicts
are computed by this project, not by CoinGecko.

## Quick start

```bash
# Python 3.11+, no dependencies (stdlib only)
cd src
python3 -m scout.run --pages 2 --out ../examples/brief-$(date +%F).md
```

With an Analyst key (unlocks authority + holder checks):

```bash
cp .env.example .env   # then put your key in .env
python3 -m scout.run --pages 2 --enrich --out ../examples/brief-$(date +%F).md
```

Run the unit tests (no network):

```bash
python3 -m unittest discover -s tests -v
```

## Configuration

Thresholds live in `config/rules.json` (min liquidity, min volume,
score cut-offs, spike limits). Edit the file, no code changes needed.

## How CoinGecko API is used

- `GET /onchain/networks/solana/new_pools` — the discovery feed: pool
  age, FDV, reserve (liquidity), volume, transactions, price changes.
  This is the core input; every number in the brief traces to it.
- `GET /onchain/networks/solana/tokens/{address}/info` (Tier B, key
  required) — mint authority, freeze authority, GT score, holder count.
- `GET /onchain/networks/solana/tokens/{address}/top_holders`
  (Tier B, key required) — holder concentration.
- `GET /onchain/pools/megafilter` (Tier B, Analyst+) — planned:
  pre-screen by liquidity/volume/age before enrichment.
- All data is attributed to the CoinGecko API in the brief, with a link
  to the GeckoTerminal pool/token page for every figure.

## How Solana is used

- All screened assets are Solana onchain pools (network id `solana`,
  quote token SOL / wSOL `So11111111111111111111111111111111111111112`).
- Pool addresses, token mints, reserves and volumes are Solana onchain
  data served by the CoinGecko onchain API. No wallet connection is
  needed because the agent never transacts — it only reads onchain data.

## Project status

- Built 8 Dec 2026, during the hackathon window.
- Tier A (keyless) verified live: 40 pools screened, brief generated
  (see `examples/brief-2026-12-08.md`).
- Tier B verified live 10 Dec 2026 with the Analyst key: 24 pools
  screened, **2 PASS · 6 WATCH · 16 AVOID**, mint/freeze authority
  checks on (see `examples/brief-2026-12-10.md`).
- Unit tests: 6/6 pass, no network needed.

## Demo video

70-second demo (no audio, slides): [`video/demo.mp4`](video/demo.mp4)
— built with Remotion, source in `video/` (`npm run` via `npx remotion render ScoutDemo demo.mp4`).

## Screenshots

Live Tier B run, 10 Dec 2026:

![Tier B terminal run](screenshots/shot-1-terminal.png)

Daily brief, PASS section (authority checks on):

![Daily brief — PASS](screenshots/shot-2-brief.png)

Daily brief, WATCH + AVOID summary:

![Daily brief — WATCH and AVOID](screenshots/shot-3-avoid.png)

## Data attribution

Data: CoinGecko API. Scores and verdicts are computed by the New-pool
scout project, not by CoinGecko.
