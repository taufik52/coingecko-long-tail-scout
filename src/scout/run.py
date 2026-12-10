"""CLI entry point: fetch new Solana pools, screen them, write the brief.

Usage:
    cd src
    python3 -m scout.run --pages 2 --out ../examples/brief-YYYY-MM-DD.md

Reads COINGECKO_API_KEY from the environment (or .env in the repo root)
when present; without a key it runs in Tier A mode on the public API.
Paper-only: reads data, writes a Markdown brief, nothing else.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scout.brief import render_brief  # noqa: E402
from scout.client import Client, CoinGeckoError  # noqa: E402
from scout.screen import apply_token_info, parse_pool, score_pool  # noqa: E402


def load_rules() -> dict:
    path = Path(__file__).resolve().parent.parent.parent / "config" / "rules.json"
    return json.loads(path.read_text())


def load_dotenv() -> None:
    env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="New-pool scout (Solana)")
    parser.add_argument("--pages", type=int, default=2, help="new_pools pages (20/page)")
    parser.add_argument("--out", type=str, default=None, help="brief output path")
    parser.add_argument("--enrich", action="store_true",
                        help="fetch token info per pool (needs API key)")
    args = parser.parse_args()

    load_dotenv()
    rules = load_rules()
    client = Client(api_key=os.environ.get("COINGECKO_API_KEY") or None)
    print(f"mode: {'Tier B (key)' if client.has_key else 'Tier A (keyless public API)'}")

    items = []
    seen_pools: set = set()
    for page in range(1, args.pages + 1):
        try:
            data = client.new_pools(page=page)
        except CoinGeckoError as e:
            print(f"new_pools page {page} failed: {e}", file=sys.stderr)
            break
        for raw in data.get("data", []):
            pool = parse_pool(raw)
            # The feed shifts between paged calls (pools are minutes old),
            # so pages can overlap — dedupe by pool address.
            if pool["pool_address"] in seen_pools:
                continue
            seen_pools.add(pool["pool_address"])
            result = score_pool(pool, rules)
            if args.enrich and client.has_key and result["verdict"] in ("PASS", "WATCH"):
                try:
                    info = client.token_info(pool["base_mint"])
                    result = apply_token_info(result, info)
                except CoinGeckoError as e:
                    result["reasons"].append(f"token info unavailable: {e}")
            items.append({"pool": pool, "result": result})
        print(f"page {page}: {len(data.get('data', []))} pools")

    brief = render_brief(items, key_available=client.has_key)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(brief)
        print(f"brief written: {out} ({len(brief)} chars)")
    else:
        print(brief)

    counts = {"PASS": 0, "WATCH": 0, "AVOID": 0}
    for item in items:
        counts[item["result"]["verdict"]] += 1
    print(f"total {len(items)} pools: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
