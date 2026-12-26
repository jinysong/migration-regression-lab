# Migration regression lab

Can a model upgrade make requests more expensive even when the app still gets cache hits?

**SIMULATED result** — Across 45 requests per setup, the upgrade raised total cost by 198.43% with the original code. Moving reusable instructions into the first developer message cut the newer model’s cost by 66.49%. The lab uses a fake API. These numbers describe the simulation only.

[Read the full report](results/report.md) · [Inspect the 180 requests](results/requests.jsonl) · [Review the assumptions](DECISIONS.md)

## What changed?

On turn 4 of the inventory conversation, both versions recorded a cache hit. The original code reused 1,348 tokens of conversation history while paying full price for 1,810 instruction tokens. The corrected code reused all 3,158 tokens. The reply stayed the same.

The fix has an upfront cost. Writing the instructions to the cache makes the first turn more expensive. The savings come from reusing them on later turns.

## Reproduce the results

Use Python 3.10 or newer from the repository root. No extra packages or API key are required.

```sh
python3 -m src.lab.runner && python3 -m src.lab.report
```

Each run replaces [results/requests.jsonl](results/requests.jsonl) with one JSON object per request. Each object includes `"simulated": true` and a decimal string for `cost` in USD. The seed (42 by default), setup, scenario and repeat form a one-word marker. Identical inputs and settings produce identical output.

## Generate the report

Run this command to rebuild [results/report.md](results/report.md) from the saved request log.

```sh
python3 -m src.lab.report
```

The report flags a regression when total cost rises by more than the `cost_regression_limit_percent` in [settings](config/settings.json). An increase of exactly 5% passes under the default limit. Regenerate the request log first if you change prices or inputs.

## Run the checks

```sh
python3 -m unittest discover -s tests -v
```

The tests cover input validation, the 1,024-token cache boundary, cost calculations, cache isolation and reproducible output. They also check the report’s hit rates and regression threshold, including a setup compared with itself.

## Cost per request

Pass one fake API response and the `shared_usd_per_million_tokens` table from [settings](config/settings.json) to `calculate_cost(usage, prices)`. It subtracts cache reads and writes from total input to find uncached input. It charges each group once, adds output charges and returns a simulated USD total as a `Decimal`. Missing, negative or non-integer counts and reads plus writes above total input raise `ValueError`.

## What changes between setups?

The original code sends reusable instructions in the top-level `instructions` field. The corrected code moves the same text into a `developer` message at the start of `input`. Each setup gets the same user messages and fixed assistant replies.

| Model label | Original code | Corrected code |
| --- | --- | --- |
| Older | A | D |
| Newer | B | C |

- **A → B** measures the upgrade with the original code.
- **B → C** isolates the effect of moving the instructions on the newer model.
- **D → C** measures the upgrade with the corrected code.
- **A → C** shows the overall outcome. Both the model and the code change.

See [settings](config/settings.json) for model labels, prices and repeat settings. The older model's price and caching behavior are **unconfirmed**. Both models use the same rates as a placeholder for that comparison.

## Why a cache hit can be misleading

Create a fresh `FakeAPI` for each conversation run. It reuses the longest matching prefix of the previous turn’s input when at least 1,024 tokens match. For a cacheable prompt of at least 1,024 tokens, it writes the remaining eligible tokens. A scripted reply counts as output and enters the next request as history. The lab approximates one token as one whitespace-separated word. The first turn starts with an empty cache.

In setup B, the fake API excludes top-level instructions from both reads and writes. These tokens count as uncached input. The [inventory conversation](scenarios/inventory.json) shows why this matters. By turn three, the conversation alone exceeds 1,024 words. Turn four repeats that entire prefix, so it can get a cache hit even while all the [shared instructions](config/instructions.txt) remain full-price.

The report compares costs and two rates across all turns, including first turns.

| Metric | Calculation |
| --- | --- |
| **Token hit rate (primary)** | Total cached tokens ÷ total input tokens |
| Request hit rate | Requests with a cache read ÷ total requests |

The [three conversations](scenarios/) each have five turns. Four setups and three repeats give **180 requests**. Repeats check that each run starts with its own empty cache. They provide no basis for claims of statistical significance.

See [draft design decisions](DECISIONS.md) for the reasoning behind the experiment.
