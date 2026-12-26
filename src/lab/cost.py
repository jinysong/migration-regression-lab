"""Calculate the simulated USD cost of one fake API response."""

from decimal import Decimal


def calculate_cost(usage, prices):
    """Use the shared_usd_per_million_tokens table from settings.json."""
    for field in ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens"):
        count = usage.get(field)
        if type(count) is not int or count < 0:
            raise ValueError(f"{field} must be a nonnegative integer")

    cached = usage["cached_tokens"]
    written = usage["cache_write_tokens"]
    uncached = usage["input_tokens"] - cached - written
    if uncached < 0:
        raise ValueError("Cached and cache-write tokens exceed input tokens")

    def charge(tokens, rate):
        return tokens * Decimal(str(prices[rate])) / 1_000_000

    return (
        charge(uncached, "input")
        + charge(cached, "cached")
        + charge(written, "cache_write_30m")
        + charge(usage["output_tokens"], "output")
    )
