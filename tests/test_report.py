import json
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lab.report import ROOT, generate, is_regression, summarize


class ReportTests(unittest.TestCase):
    def test_weighted_rates_include_first_turn(self):
        rows = [
            dict(cost="0.003", input_tokens=1200, cached_tokens=0),
            dict(cost="0.001", input_tokens=1800, cached_tokens=1200),
        ]
        self.assertEqual(summarize(rows), (Decimal("0.004"), Decimal("0.4"), Decimal("0.5")))

    def test_self_comparison_and_strict_threshold(self):
        base = summarize([dict(cost="1", input_tokens=100, cached_tokens=0)])
        self.assertFalse(is_regression(base, base, 5))
        for price, expected in [("0.99", False), ("1.05", False), ("1.050001", True)]:
            with self.subTest(price=price):
                after = base._replace(cost=Decimal(price))
                self.assertEqual(is_regression(base, after, 5), expected)

    def test_report_from_saved_requests(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config").mkdir()
            (root / "results").mkdir()
            log = Path("results/requests.jsonl")
            (root / log).write_bytes((ROOT / log).read_bytes())
            settings = root / "config/settings.json"
            output = root / "results/report.md"
            for limit, flag in [(5, "Yes"), (200, "No")]:
                settings.write_text(json.dumps({"cost_regression_limit_percent": limit}))
                generate(root)
                report = output.read_text()
                self.assertTrue(report.startswith("**SIMULATED**"))
                for pair in ("A → B", "B → C", "D → C", "A → C"):
                    self.assertIn(pair, report)
                upgrade = next(line for line in report.splitlines() if line.startswith("| A → B"))
                self.assertTrue(upgrade.endswith(f"| {flag} |"))
                self.assertIn("| 1 | $0.0358380 | $0.0446850 |", report)
                self.assertIn("inventory turn 4", report)
                self.assertIn("$0.0038623 in B and $0.0004233 in C", report)
                self.assertIn("## Limitations", report)
