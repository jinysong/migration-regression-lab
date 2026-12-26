"""Summarize the saved SIMULATED experiment without replaying requests."""

import json
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]


class Metrics(NamedTuple):
    cost: Decimal
    token_rate: Decimal
    request_rate: Decimal


def total_cost(rows):
    return sum(Decimal(row["cost"]) for row in rows)


def summarize(rows):
    cached = sum(row["cached_tokens"] for row in rows)
    inputs = sum(row["input_tokens"] for row in rows)
    hits = sum(row["cached_tokens"] > 0 for row in rows)
    return Metrics(total_cost(rows), Decimal(cached) / inputs, Decimal(hits) / len(rows))


def is_regression(before, after, limit):
    return (after.cost - before.cost) * 100 > before.cost * limit


def render(rows, limit):
    groups = {key: [r for r in rows if r["setup"] == key] for key in "ABCD"}
    metrics = {key: summarize(group) for key, group in groups.items()}
    a, b, c = (metrics[key].cost for key in "ABC")
    lines = [
        f"**SIMULATED** — With the original code, the upgrade raised total cost by "
        f"{(b-a)/a:.2%}, and moving reusable instructions into the first developer "
        f"message cut the newer model’s cost by {(b-c)/b:.2%}.",
        "",
        "## Four comparisons",
        "",
        "A and B use the original code on the older and newer models, respectively. "
        "C uses the corrected code on the newer model and D uses it on the older model.",
        "",
        "| Setup | Total USD | Token hit rate | Request hit rate |",
        "|---|---:|---:|---:|",
    ]
    for key, m in metrics.items():
        lines.append(f"| {key} | ${m.cost:.7f} | {m.token_rate:.2%} | {m.request_rate:.2%} |")

    lines.extend([
        "",
        "The primary rate divides all cached tokens by all input tokens. "
        "The request rate counts requests with any cache read out of all requests. "
        "Both include first turns.",
        "",
        f"Only a cost increase above {limit}% triggers a regression. "
        "Hit rate changes are in percentage points (pp).",
        "",
        "| Comparison | Cost change | Token change (pp) | Request change (pp) | Regression |",
        "|---|---:|---:|---:|---|",
    ])
    for start, end, label in [
        ("A", "B", "Upgrade with original code"),
        ("B", "C", "Code fix on newer model"),
        ("D", "C", "Upgrade with corrected code"),
        ("A", "C", "Overall outcome only"),
    ]:
        old, new = metrics[start], metrics[end]
        flag = "Yes" if is_regression(old, new, limit) else "No"
        lines.append(
            f"| {start} → {end} · {label} | {(new.cost-old.cost)/old.cost:.2%} "
            f"| {(new.token_rate-old.token_rate)*100:.2f} "
            f"| {(new.request_rate-old.request_rate)*100:.2f} | {flag} |"
        )

    lines.extend([
        "",
        "## Cost by turn",
        "",
        "Each row totals all scenarios and repeats. C costs more on turn 1 because "
        "writing the initial prefix costs more per token than uncached input. "
        "Later turns reuse the instructions at the lower cached rate.",
        "",
        "| Turn | B (USD) | C (USD) |",
        "|---|---:|---:|",
    ])
    for turn in sorted({r["turn"] for r in rows}):
        costs = [total_cost(r for r in groups[k] if r["turn"] == turn) for k in "BC"]
        lines.append(f"| {turn} | ${costs[0]:.7f} | ${costs[1]:.7f} |")

    example = {r["setup"]: r for r in rows if r["scenario"] == "inventory"
               and r["repeat"] == 1 and r["turn"] == 4}
    original, fixed = example["B"], example["C"]
    full_price = original["input_tokens"] - original["cached_tokens"] - original["cache_write_tokens"]
    lines.extend([
        "",
        "## Why a cache hit can mislead",
        "",
        f"On inventory turn 4 (repeat 1), both requests hit the cache. "
        f"B reused {original['cached_tokens']:,} history tokens but paid full price for "
        f"{full_price:,} instruction tokens. C reused {fixed['cached_tokens']:,} tokens "
        f"including the instructions. Both wrote {original['cache_write_tokens']} new tokens "
        f"and returned {original['output_tokens']} output tokens. "
        f"The request cost ${original['cost']} in B and ${fixed['cost']} in C.",
        "",
        "## Limitations",
        "",
        "- Each whitespace-separated word counts as one token, an approximation.",
        "- The older model’s price and caching behavior are unconfirmed. "
        "The simulation uses the newer rates for both models and assumes the older "
        "model can cache top-level instructions.",
        "- A, C and D match because these assumptions give them the same eligible "
        "prefixes and prices. These results describe the simulation only.",
        "- Repeats check cache isolation only.",
    ])
    return "\n".join(lines) + "\n"


def generate(root=ROOT):
    settings = json.loads((root / "config/settings.json").read_text())
    results = root / "results"
    with (results / "requests.jsonl").open() as log:
        rows = [json.loads(line) for line in log]
    report = render(rows, settings["cost_regression_limit_percent"])
    (results / "report.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    generate()
