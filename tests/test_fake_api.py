import json
import unittest
from pathlib import Path

from src.lab.fake_api import FakeAPI

ROOT = Path(__file__).resolve().parents[1]
SETUPS = json.loads((ROOT / "config/settings.json").read_text())["setups"]
INSTRUCTIONS = (ROOT / "config/instructions.txt").read_text()


def message(role, content):
    return {"role": role, "content": content}


class FakeAPITests(unittest.TestCase):
    def check_usage(self, usage, total, cached, written, output, uncached):
        self.assertEqual(usage, dict(input_tokens=total, cached_tokens=cached,
                                     cache_write_tokens=written, output_tokens=output))
        self.assertLessEqual(cached + written, total)
        self.assertEqual(total - cached - written, uncached)

    def test_boundary_and_first_turn(self):
        for size in (1023, 1024):
            with self.subTest(size=size):
                api = FakeAPI("older")
                messages = [message("user", "word " * size)]
                eligible = size if size == 1024 else 0
                first = api.respond(messages=messages, reply="two words")
                self.check_usage(first, size, 0, eligible, 2, size - eligible)
                second = api.respond(messages=messages, reply="done")
                self.check_usage(second, size, eligible, 0, 1, size - eligible)

    def test_partial_match_only_uses_previous_turn(self):
        for common in (1023, 1024):
            with self.subTest(common=common):
                api = FakeAPI("newer")
                for api_call_index, tail in enumerate(("a", "b", "a")):
                    content = "word " * common + tail + " identical suffix"
                    usage = api.respond(messages=[message("user", content)], reply="ok")
                    cached = 1024 if common == 1024 and api_call_index else 0
                    self.check_usage(usage, common + 3, cached, common + 3 - cached, 1, 0)

    def test_all_setups_start_fresh_and_reuse_eligible_instructions(self):
        for setup, (model, placement) in SETUPS.items():
            for repeat in (1, 2):
                with self.subTest(setup=setup, repeat=repeat):
                    api = FakeAPI(model)
                    instructions = f"repeat-{repeat} " + "rule " * 1023
                    messages = []
                    if placement == "corrected":
                        messages.append(message("developer", instructions))
                        instructions = ""
                    messages.append(message("user", "hello"))
                    first = api.respond(messages=messages, instructions=instructions, reply="hi")
                    messages.extend([message("assistant", "hi"), message("user", "again")])
                    second = api.respond(messages=messages, instructions=instructions, reply="ok")
                    if setup == "B":
                        self.check_usage(first, 1025, 0, 0, 1, 1025)
                        self.check_usage(second, 1027, 0, 0, 1, 1027)
                    else:
                        self.check_usage(first, 1025, 0, 1025, 1, 0)
                        self.check_usage(second, 1027, 1025, 2, 1, 0)

    def test_inventory_b(self):
        turns = json.loads((ROOT / "scenarios/inventory.json").read_text())
        expected = [
            (2256, 0, 0, 5, 2256),
            (2707, 0, 0, 5, 2707),
            (3158, 0, 1348, 5, 1810),
            (3169, 1348, 11, 8, 1810),
            (3184, 1359, 15, 8, 1810),
        ]
        for repeat in (1, 2):
            api = FakeAPI(SETUPS["B"][0])
            messages = []
            for index, turn in enumerate(turns):
                messages.append(message("user", turn["user"]))
                usage = api.respond(messages=messages, reply=turn["assistant"],
                                    instructions=f"repeat-{repeat} {INSTRUCTIONS}")
                self.check_usage(usage, *expected[index])
                messages.append(message("assistant", turn["assistant"]))
