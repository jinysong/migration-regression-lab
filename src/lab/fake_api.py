"""SIMULATED token usage for one conversation per FakeAPI instance."""

MIN_PREFIX = 1024


class FakeAPI:
    def __init__(self, model):
        """Use the older or newer model key from settings.json."""
        if model not in ("older", "newer"):
            raise ValueError("Expected an older or newer model key")
        self.model = model
        self._previous = []

    def respond(self, *, messages, reply, instructions=""):
        """Receive the full input message list and the scripted output."""
        top_level = instructions.split()
        prompt = top_level.copy() if self.model == "older" else []
        for message in messages:
            prompt.extend(message["content"].split())

        # Newer models count top-level instructions outside the cacheable prefix.
        input_tokens = len(prompt)
        if self.model == "newer":
            input_tokens += len(top_level)

        matched = 0
        for old, new in zip(self._previous, prompt):
            if old != new:
                break
            matched += 1

        cached = matched if matched >= MIN_PREFIX else 0
        self._previous = prompt if len(prompt) >= MIN_PREFIX else []
        return {
            "input_tokens": input_tokens,
            "cached_tokens": cached,
            "cache_write_tokens": len(self._previous) - cached,
            "output_tokens": len(reply.split()),
        }
