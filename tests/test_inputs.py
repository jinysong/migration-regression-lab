import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = json.loads((ROOT / "config/settings.json").read_text())
SCRIPTS = {p.stem: json.loads(p.read_text()) for p in (ROOT / "scenarios").glob("*.json")}


class InputTests(unittest.TestCase):
    def test_setup_pairs(self):
        self.assertEqual(SETTINGS["setups"], {
            "A": ["older", "original"], "B": ["newer", "original"],
            "C": ["newer", "corrected"], "D": ["older", "corrected"],
        })
        models = SETTINGS["models"]
        self.assertNotEqual(models["older"]["name"], models["newer"]["name"])
        self.assertIn("unconfirmed", models["older"]["price_status"])

    def test_shared_prices(self):
        self.assertEqual(SETTINGS["shared_usd_per_million_tokens"], {
            "input": 2, "cached": 0.10, "cache_write_30m": 2.50, "output": 10,
        })

    def test_fixed_turns(self):
        self.assertEqual(len(SCRIPTS), 3)
        for name, turns in SCRIPTS.items():
            self.assertEqual(len(turns), 5, name)
            for turn in turns:
                self.assertEqual(set(turn), {"user", "assistant"})
                for message in turn.values():
                    self.assertIsInstance(message, str)
                    self.assertTrue(message.strip())

    def test_planned_record_count(self):
        self.assertEqual(SETTINGS["seed"], 42)
        self.assertEqual(SETTINGS["repeats"], 3)
        turns = sum(map(len, SCRIPTS.values()))
        self.assertEqual(turns * len(SETTINGS["setups"]) * SETTINGS["repeats"], 180)

    def test_long_history_before_last_turn(self):
        history = []
        requests = []
        for turn in SCRIPTS["inventory"]:
            history.extend(turn["user"].split())
            requests.append(history.copy())
            history.extend(turn["assistant"].split())
        self.assertGreater(len(requests[2]), 1024)
        self.assertEqual(requests[2], requests[3][:len(requests[2])])

    def test_instruction_length(self):
        words = (ROOT / "config/instructions.txt").read_text().split()
        self.assertTrue(1800 <= len(words) <= 2200, len(words))
