**SIMULATED** — With the original code, the upgrade raised total cost by 198.43%, and moving reusable instructions into the first developer message cut the newer model’s cost by 66.49%.

## Four comparisons

A and B use the original code on the older and newer models, respectively. C uses the corrected code on the newer model and D uses it on the older model.

| Setup | Total USD | Token hit rate | Request hit rate |
|---|---:|---:|---:|
| A | $0.0627312 | 78.99% | 80.00% |
| B | $0.1872111 | 8.22% | 13.33% |
| C | $0.0627312 | 78.99% | 80.00% |
| D | $0.0627312 | 78.99% | 80.00% |

The primary rate divides all cached tokens by all input tokens. The request rate counts requests with any cache read out of all requests. Both include first turns.

Only a cost increase above 5% triggers a regression. Hit rate changes are in percentage points (pp).

| Comparison | Cost change | Token change (pp) | Request change (pp) | Regression |
|---|---:|---:|---:|---|
| A → B · Upgrade with original code | 198.43% | -70.77 | -66.67 | Yes |
| B → C · Code fix on newer model | -66.49% | 70.77 | 66.67 | No |
| D → C · Upgrade with corrected code | 0.00% | 0.00 | 0.00 | No |
| A → C · Overall outcome only | 0.00% | 0.00 | 0.00 | No |

## Cost by turn

Each row totals all scenarios and repeats. C costs more on turn 1 because writing the initial prefix costs more per token than uncached input. Later turns reuse the instructions at the lower cached rate.

| Turn | B (USD) | C (USD) |
|---|---:|---:|
| 1 | $0.0358380 | $0.0446850 |
| 2 | $0.0387480 | $0.0058419 |
| 3 | $0.0436200 | $0.0059844 |
| 4 | $0.0341529 | $0.0028419 |
| 5 | $0.0348522 | $0.0033780 |

## Why a cache hit can mislead

On inventory turn 4 (repeat 1), both requests hit the cache. B reused 1,348 history tokens but paid full price for 1,810 instruction tokens. C reused 3,158 tokens including the instructions. Both wrote 11 new tokens and returned 8 output tokens. The request cost $0.0038623 in B and $0.0004233 in C.

## Limitations

- Each whitespace-separated word counts as one token, an approximation.
- The older model’s price and caching behavior are unconfirmed. The simulation uses the newer rates for both models and assumes the older model can cache top-level instructions.
- A, C and D match because these assumptions give them the same eligible prefixes and prices. These results describe the simulation only.
- Repeats check cache isolation only.
