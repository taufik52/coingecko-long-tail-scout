"""Unit tests for the screening rules (no network). Run: python3 -m pytest tests/ -q
or: python3 -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from scout.screen import parse_pool, score_pool


def make_pool(**overrides):
    base = {
        "pool_address": "TESTpool1111111111111111111111111111111111",
        "name": "TEST / SOL",
        "base_mint": "TESTmint111111111111111111111111111111111",
        "pool_created_at": "2026-12-08T00:00:00Z",
        "age_min": 120.0,
        "fdv_usd": 50000.0,
        "liquidity_usd": 20000.0,
        "volume_h24_usd": 5000.0,
        "volume_m5_usd": 50.0,
        "buys_h24": 40,
        "sells_h24": 20,
        "unique_traders_h24": 15,
        "price_change_m5_pct": 5.0,
        "price_change_h24_pct": 20.0,
        "price_usd": 0.001,
    }
    base.update(overrides)
    return base


class TestScreen(unittest.TestCase):
    def test_healthy_pool_passes(self):
        result = score_pool(make_pool())
        self.assertEqual(result["verdict"], "PASS")
        self.assertGreaterEqual(result["score"], 70)

    def test_thin_liquidity_avoids(self):
        result = score_pool(make_pool(liquidity_usd=300.0))
        self.assertEqual(result["verdict"], "AVOID")

    def test_dead_volume_avoids(self):
        result = score_pool(make_pool(volume_h24_usd=0.0, buys_h24=0, sells_h24=0,
                                      unique_traders_h24=0))
        self.assertEqual(result["verdict"], "AVOID")

    def test_sell_only_flow_avoids(self):
        result = score_pool(make_pool(buys_h24=0, sells_h24=12))
        self.assertEqual(result["verdict"], "AVOID")

    def test_spike_penalised(self):
        calm = score_pool(make_pool())
        spiky = score_pool(make_pool(price_change_m5_pct=900.0))
        self.assertLess(spiky["score"], calm["score"])

    def test_parse_pool_flattens_api_shape(self):
        raw = {
            "attributes": {
                "address": "POOL1", "name": "ABC / SOL",
                "pool_created_at": "2026-12-08T00:00:00Z",
                "fdv_usd": "12345", "reserve_in_usd": "8000",
                "base_token_price_usd": "0.01",
                "volume_usd": {"h24": "2000", "m5": "10"},
                "transactions": {"h24": {"buys": 5, "sells": 2, "unique_traders": 4}},
                "price_change_percentage": {"m5": "3.5", "h24": "12.0"},
            },
            "relationships": {"base_token": {"data": {"id": "solana_MINT1"}}},
        }
        pool = parse_pool(raw)
        self.assertEqual(pool["pool_address"], "POOL1")
        self.assertEqual(pool["base_mint"], "MINT1")
        self.assertEqual(pool["liquidity_usd"], 8000.0)
        self.assertEqual(pool["unique_traders_h24"], 4)


if __name__ == "__main__":
    unittest.main()
