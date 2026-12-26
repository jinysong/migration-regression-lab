import json
import unittest
from decimal import Decimal
from pathlib import Path

from src.lab.cost import calculate_cost

ROOT = Path(__file__).resolve().parents[1]
PRICES = json.loads((ROOT / "config/settings.json").read_text())["shared_usd_per_million_tokens"]
USAGE = {
    "input_tokens": 2000,
    "cached_tokens": 1500,
    "cache_write_tokens": 200,
    "output_tokens": 40,
}


class CostTests(unittest.TestCase):
    def test_hand_calculation(self):
        # In microdollars, 300 x 2 + 1500 x 0.10 + 200 x 2.50 + 40 x 10 = 1650.
        self.assertEqual(calculate_cost(USAGE, PRICES), Decimal("0.001650"))

    def test_no_caching(self):
        usage = dict(USAGE, input_tokens=100, cached_tokens=0, cache_write_tokens=0)
        self.assertEqual(calculate_cost(usage, PRICES), Decimal("0.000600"))

    def test_uses_supplied_prices(self):
        prices = dict(PRICES, cached=0.20)
        self.assertEqual(calculate_cost(USAGE, prices), Decimal("0.001800"))

    def test_invalid_counts(self):
        for field in USAGE:
            for value in (-1, 1.5, True, "1", None):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    calculate_cost({**USAGE, field: value}, PRICES)
            incomplete = USAGE.copy()
            del incomplete[field]
            with self.subTest(missing=field), self.assertRaises(ValueError):
                calculate_cost(incomplete, PRICES)

    def test_excess_input_counts(self):
        for cached, written in ((1500, 501), (2001, 0), (0, 2001)):
            usage = dict(USAGE, cached_tokens=cached, cache_write_tokens=written)
            with self.subTest(usage=usage), self.assertRaises(ValueError):
                calculate_cost(usage, PRICES)
