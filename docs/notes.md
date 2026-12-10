# Working notes — New-pool scout

## Endpoint map (verified live 8 Dec 2026, ~01:54 WIB)

Public base `https://api.coingecko.com/api/v3`, **no key**:

| Endpoint | Result keyless | Notes |
|---|---|---|
| `GET /onchain/networks/solana/new_pools?page=N` | 200 (20 pools/page) | Pool attrs: name, pool_created_at, fdv_usd, reserve_in_usd (=liquidity), volume_usd m5/h24, transactions h24 (buys/sells/buyers/sellers/unique_traders), price_change_percentage m5–h24 |
| `GET /onchain/networks/solana/trending_pools` | 200 | Same pool shape |
| `GET /onchain/networks/solana/tokens/{addr}/info` | **401** | "Requests without API key are not allowed" — despite KIT.md listing it as plan "All". Needs key. |
| `GET /onchain/networks/solana/tokens/{addr}` | **401** | Same |
| `GET /onchain/simple/networks/solana/token_price/{addr}` | **401** | Same |
| `GET /onchain/networks/solana/pools/{pool}/ohlcv/day` | **401** | Same |

Conclusion: the keyless tier can only screen on **pool-level** data
(new_pools). Token authority (mint/freeze), GT score, holders, OHLCV and
megafilter all need the Analyst key (pro base + `x-cg-pro-api-key`).

## Design decisions

- **Two tiers, one code path.** `Client` picks the public base without a
  key and the pro base with one. Tier A screens on pool data only and the
  brief says so explicitly ("authority checks: off"). Tier B (`--enrich`)
  fetches token info for PASS/WATCH pools and can flip a verdict to AVOID
  on live mint authority.
- **Stdlib only, no pip installs.** `urllib` + `json`. No venv needed.
  Rate limit: 1 call per 6s, far under the public limit.
- **Rules are data, not code.** Thresholds live in `config/rules.json`.
- **Scores are ours.** The brief states scores/verdicts are computed by
  this project, not CoinGecko (required by the kit rules).
- **Paper-only.** The agent reads data and writes a Markdown brief. No
  wallet, no signing, no transactions anywhere in the code.

## Test run (8 Dec 2026, keyless)

- `python3 -m scout.run --pages 2 --out ../examples/brief-2026-12-08.md`
- 2 API calls, 40 pools screened. See `examples/brief-2026-12-08.md`.
- Unit tests: `python3 -m unittest discover -s tests -v` (6 tests, no network).

## Still to do (before submission, deadline 16 Dec 06:59 WIB)

1. Analyst key (being claimed separately) → `.env`, re-run with `--enrich`
   to verify Tier B end to end.
2. README final polish + 2–4 screenshots (terminal output / brief render).
3. Demo video ≤ 3 min (Remotion pipeline verified working 8 Dec).
4. Push to a public GitHub repo; submit on Superteam Earn (AI Agents track).
5. Optional: daily cron producing the brief; Telegram/Discord posting is
   out of scope for the hackathon entry (brief is a Markdown file).
