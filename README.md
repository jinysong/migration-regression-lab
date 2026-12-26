# Migration regression lab

After a model upgrade, requests still succeed and the logs still show cache hits. Why has the cost nearly tripled?

This Python lab investigates how a change in the way an API handles reusable instructions can raise costs. It replays the same conversations, traces the extra charges to specific input tokens, and checks whether a small change to the request fixes the problem.

**SIMULATED result** — With the original code, the upgrade increased total cost by **198.43%**. Moving the instructions into the first message reduced the newer model’s cost by **66.49%**, bringing it back to the original baseline. The lab uses a fake API and scripted replies. These figures describe the simulation only.

[Read the report](results/report.md) · [Inspect the request log](results/requests.jsonl) · [Review the design decisions](DECISIONS.md)

## Investigation

### 1. Reproduce the problem

The [runner](src/lab/runner.py) replays three [five-turn conversations](scenarios/) with identical user messages and fixed assistant replies. Each request includes the conversation so far. Every conversation starts with an empty cache.

First, compare A and B. Only the model changes. Then compare B and C. Only the placement of the reusable instructions changes.

| Setup | Model | Where the app sends instructions |
|---|---|---|
| A | Older | Top-level `instructions` |
| B | Newer | Top-level `instructions` |
| C | Newer | First `developer` message in `input` |
| D | Older | First `developer` message in `input` |

D and C show what happens when the model changes with the fix in place. A and C show the overall outcome, since both the model and the code change.

### 2. Inspect a request that still gets a cache hit

On [inventory turn 4](scenarios/inventory.json), the user asks, “How many items across all zones?” Both B and C return the same scripted answer. Both record a cache hit.

| SIMULATED usage | B · Original | C · Corrected |
|---|---:|---:|
| Total input tokens | 3,169 | 3,169 |
| Read from cache | 1,348 | 3,158 |
| Written to cache | 11 | 11 |
| Charged at full input price | 1,810 | 0 |
| Output tokens | 8 | 8 |
| Request cost | $0.0038623 | $0.0004233 |

The key clue is the **1,810 full-price tokens** in B. Subtracting cache reads and writes from total input leaves exactly the length of the [reusable instructions](config/instructions.txt) plus the repeat marker.

### 3. Trace the extra charge

The [fake API](src/lab/fake_api.py) can reuse the beginning of the previous request when at least 1,024 tokens match exactly. In B, the conversation history crosses that threshold on turn 3. That explains the cache hit on turn 4.

Under the newer model’s simulated rules, top-level instructions fall outside the cacheable input. The [cost calculator](src/lab/cost.py) therefore charges the full input rate for those instructions on every turn, even when the history is reused.

### 4. Change where the instructions go

In C, the app puts the same instructions in a `developer` message at the start of `input`. They now form a stable beginning that later requests can reuse.

There is an upfront cost. On turn 1, writing the instructions to the cache costs more than paying the ordinary input rate. Across these five-turn conversations, savings on later turns outweigh that first write.

### 5. Verify the fix

The [report](results/report.md) flags a regression when total cost rises by more than the [configured limit](config/settings.json) of 5%. Only A → B exceeds that limit.

| SIMULATED totals · 45 requests per setup | Cost (USD) | Token hit rate | Request hit rate |
|---|---:|---:|---:|
| A · Older, original | $0.0627312 | 78.99% | 80.00% |
| B · Newer, original | $0.1872111 | 8.22% | 13.33% |
| C · Newer, corrected | $0.0627312 | 78.99% | 80.00% |
| D · Older, corrected | $0.0627312 | 78.99% | 80.00% |

**Token hit rate** measures the share of all input tokens read from cache. **Request hit rate** measures the share of requests with any cache read. Both include first turns. When investigating a cost increase, check how much of each request was reused. Even a small cached portion counts as a request hit.

## Run the lab

Use Python 3.10 or newer from the repository root. No API key or third-party packages are required.

Rebuild the 180 simulated request records and the Markdown report.

```sh
python3 -m src.lab.runner && python3 -m src.lab.report
```

To rebuild only the report from the saved request log, run `python3 -m src.lab.report`.

Run the [tests](tests/) to check cache isolation, token accounting, cost calculations, reproducibility and regression detection.

```sh
python3 -m unittest discover -s tests -v
```

## Limits of the simulation

- Each whitespace-separated word counts as one token. Actual tokenization can differ.
- The older model’s pricing and caching behavior are unconfirmed. The lab uses the same prices for both models and assumes the older model can cache top-level instructions. Those assumptions explain why A, C and D match.
- Three repeats per conversation check cache isolation. They do not measure statistical uncertainty. With the same inputs and seed (42 by default), rerunning the lab replaces both output files with identical results.
