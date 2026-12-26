# Migration regression lab

Can a model upgrade make requests more expensive even when the app still gets cache hits? This Python project explores one possible cause. The conversation history may still be cached while the app pays full price for the same instructions on every turn.

**SIMULATED experiment.** The repository currently contains the experiment inputs, a [fake API](src/lab/fake_api.py), a [cost calculator](src/lab/cost.py) a [runner](src/lab/runner.py) and tests. The report is planned. There are no live API calls or benchmark results. The caching rules below are assumptions for the simulation.

## Run the SIMULATED experiment

From the repository root, run this command.

```sh
python3 -m src.lab.runner
```

Each run replaces [results/requests.jsonl](results/requests.jsonl) with one JSON object per request. Each object includes `"simulated": true` and a decimal string for `cost` in USD. The seed (42 by default), setup, scenario and repeat form a one-word marker. Identical inputs and settings produce identical output.

## Run the checks

Use Python 3.10 or newer. From the repository root, run this command with no extra packages or API key.

```sh
python3 -m unittest discover -s tests -v
```

The checks validate the setup pairs, shared prices, scripted turns, instruction length, long conversation prefix and 180 unique request records, fresh caches and byte-for-byte reproducibility. They also check cache reads and writes across all four setups, including the 1,023 and 1,024 token boundary.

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

See [settings](config/settings.json) for model labels, prices and repeat settings. The older model's price is **unconfirmed**. Both models use the same rates as a placeholder for that comparison.

## Why a cache hit can be misleading

Create a fresh `FakeAPI` for each conversation run. It reuses the longest matching prefix of the previous turn’s input when at least 1,024 tokens match. For a cacheable prompt of at least 1,024 tokens, it writes the remaining eligible tokens. A scripted reply counts as output and enters the next request as history. The lab approximates one token as one whitespace-separated word. The first turn starts with an empty cache.

In setup B, the fake API excludes top-level instructions from both reads and writes. These tokens count as uncached input. The [inventory conversation](scenarios/inventory.json) shows why this matters. By turn three, the conversation alone exceeds 1,024 words. Turn four repeats that entire prefix, so it can get a cache hit even while all the [shared instructions](config/instructions.txt) remain full-price.

The planned report will compare costs and two rates across all turns, including first turns.

| Metric | Calculation |
| --- | --- |
| **Token hit rate (primary)** | Total cached tokens ÷ total input tokens |
| Request hit rate | Requests with a cache read ÷ total requests |

The [three conversations](scenarios/) each have five turns. Four setups and three repeats give **180 requests**. Repeats check that each run starts with its own empty cache. They provide no basis for claims of statistical significance.

See [draft design decisions](DECISIONS.md) for the reasoning behind the experiment.
