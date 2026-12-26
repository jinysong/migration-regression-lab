import json
import unittest
from decimal import Decimal
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.lab import runner
from src.lab.cost import calculate_cost
from src.lab.fake_api import FakeAPI


class RunnerTests(unittest.TestCase):
    def test_complete_request_log(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "requests.jsonl"
            runner.run(path)
            rows = [json.loads(line) for line in path.read_text().splitlines()]

        expected = set(product("ABCD", ("inventory", "packing", "workshop"),
                               range(1, 4), range(1, 6)))
        self.assertEqual(len(rows), 180)
        self.assertEqual({
            (r["setup"], r["scenario"], r["repeat"], r["turn"]) for r in rows
        }, expected)

        settings = json.loads((runner.ROOT / "config/settings.json").read_text())
        for row in rows:
            self.assertIs(row["simulated"], True)
            model = settings["setups"][row["setup"]][0]
            self.assertEqual(row["model"], settings["models"][model]["name"])
            cost = calculate_cost(row, settings["shared_usd_per_million_tokens"])
            self.assertEqual(Decimal(row["cost"]), cost)

    def test_fresh_cache_for_each_run(self):
        with patch.object(runner, "FakeAPI", wraps=FakeAPI) as factory:
            rows = list(runner.records())
        self.assertEqual(factory.call_count, 36)
        for row in rows:
            if row["turn"] == 1:
                self.assertEqual(row["cached_tokens"], 0)
            elif row["setup"] != "B":
                self.assertGreaterEqual(row["cached_tokens"], 1024)
            elif row["scenario"] == "inventory":
                self.assertEqual(row["cached_tokens"], {4: 1348, 5: 1359}.get(row["turn"], 0))

    def test_repeat_run_replaces_log_with_identical_bytes(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "results/requests.jsonl"
            runner.run(path)
            first = path.read_bytes()
            runner.run(path)
            self.assertEqual(path.read_bytes(), first)
