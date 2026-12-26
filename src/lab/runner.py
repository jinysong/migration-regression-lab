"""Replay the SIMULATED experiment and replace the request log."""

import json
from pathlib import Path

from .cost import calculate_cost
from .fake_api import FakeAPI

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "results/requests.jsonl"


def replay(model, placement, instructions, turns):
    api = FakeAPI(model)
    messages = []
    if placement == "corrected":
        messages.append({"role": "developer", "content": instructions})
        instructions = ""

    for turn in turns:
        messages.append({"role": "user", "content": turn["user"]})
        yield api.respond(messages=messages, instructions=instructions, reply=turn["assistant"])
        messages.append({"role": "assistant", "content": turn["assistant"]})


def records():
    settings = json.loads((ROOT / "config/settings.json").read_text())
    body = (ROOT / "config/instructions.txt").read_text()
    prices = settings["shared_usd_per_million_tokens"]
    scenarios = {
        path.stem: json.loads(path.read_text())
        for path in sorted((ROOT / "scenarios").glob("*.json"))
    }
    for setup, (model, placement) in settings["setups"].items():
        for scenario, turns in scenarios.items():
            for repeat in range(1, settings["repeats"] + 1):
                marker = f"{settings['seed']}-{setup}-{scenario}-{repeat}"
                responses = replay(model, placement, f"{marker} {body}", turns)
                for turn, usage in enumerate(responses, start=1):
                    yield {
                        "simulated": True,
                        "setup": setup,
                        "model": settings["models"][model]["name"],
                        "scenario": scenario,
                        "repeat": repeat,
                        "turn": turn,
                        **usage,
                        "cost": format(calculate_cost(usage, prices), "f"),
                    }


def run(output=OUTPUT):
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as log:
        for record in records():
            log.write(json.dumps(record) + "\n")


if __name__ == "__main__":
    run()
    print(f"SIMULATED requests saved to {OUTPUT}")
