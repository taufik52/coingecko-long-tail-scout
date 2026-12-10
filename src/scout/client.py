"""CoinGecko API client for the New-pool scout.

Two tiers, same code path:
- Keyless: public base https://api.coingecko.com/api/v3. Only a few
  onchain endpoints answer without a key (verified 8 Dec 2026):
  new_pools and trending_pools return 200; token info, token,
  token_price and OHLCV return 401.
- With an Analyst key: pro base https://pro-api.coingecko.com/api/v3
  with header x-cg-pro-api-key. Unlocks token info (mint/freeze
  authority, GT score, holders), megafilter and top holders.

Stdlib only (urllib). Throttles to stay well under the public
rate limit: one call per `min_interval_s` (default 6s).
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

PUBLIC_BASE = "https://api.coingecko.com/api/v3"
PRO_BASE = "https://pro-api.coingecko.com/api/v3"


class CoinGeckoError(Exception):
    """Raised for non-200 responses, with the HTTP status attached."""

    def __init__(self, status: int, message: str):
        super().__init__(f"CoinGecko HTTP {status}: {message}")
        self.status = status


class Client:
    def __init__(self, api_key: str | None = None, min_interval_s: float = 6.0):
        self.api_key = api_key or None
        self.base = PRO_BASE if self.api_key else PUBLIC_BASE
        self.min_interval_s = min_interval_s
        self._last_call = 0.0

    @property
    def has_key(self) -> bool:
        return self.api_key is not None

    def _get(self, path: str, params: dict | None = None) -> dict:
        wait = self.min_interval_s - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        if self.api_key:
            req.add_header("x-cg-pro-api-key", self.api_key)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                self._last_call = time.monotonic()
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            self._last_call = time.monotonic()
            try:
                body = json.loads(e.read().decode("utf-8"))
                msg = body.get("status", {}).get("error_message", e.reason)
            except Exception:
                msg = e.reason
            raise CoinGeckoError(e.code, msg) from e

    # -- Keyless endpoints (verified 200 without a key) -------------------
    def new_pools(self, page: int = 1) -> dict:
        """Newest pools on Solana, 20 per page, newest first."""
        return self._get("/onchain/networks/solana/new_pools", {"page": page})

    def trending_pools(self) -> dict:
        return self._get("/onchain/networks/solana/trending_pools")

    # -- Key-only endpoints (401 without a key) ---------------------------
    def token_info(self, address: str) -> dict:
        """Name, logo, GT score, mint/freeze authority, holder count."""
        return self._get(f"/onchain/networks/solana/tokens/{address}/info")

    def token(self, address: str) -> dict:
        """Market data + top pools for a token."""
        return self._get(
            f"/onchain/networks/solana/tokens/{address}", {"include": "top_pools"}
        )

    def top_holders(self, address: str) -> dict:
        return self._get(f"/onchain/networks/solana/tokens/{address}/top_holders")

    def megafilter(self, **params) -> dict:
        """Screen pools by liquidity, volume, age, checks (Analyst+)."""
        params.setdefault("networks", "solana")
        return self._get("/onchain/pools/megafilter", params)
