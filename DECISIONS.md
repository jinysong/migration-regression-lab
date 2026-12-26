# Draft decisions for the author to rewrite

- Use Python's standard library and JSON files. A database and external test framework would add setup work for three small scripts.
- Use four setups instead of three. D lets us compare models with corrected code held constant. A to C changes two things and only describes the overall outcome.
- Store each reply once instead of generating it. All setups can replay identical messages. Use seed 42 and three repeats to check isolation, with no statistical claims.
- Count whitespace-separated words instead of using a model tokenizer. This approximation keeps the threshold easy to check. Keep the shared instruction body separate so the runner can prepend a repeat marker later.
- Include a long inventory review alongside two short scripts. Short scripts alone could hide a bug that disables all caching in B. Isolate each conversation's cache because B excludes the instruction marker.
- Share one price table instead of guessing older rates. The older price is an unconfirmed placeholder. Use the supplied newer rates for this simulation.
- Report both hit rates including first turns. A request hit alone cannot show how much input was reused, so the primary measure is cached tokens divided by total input tokens.
- Give each conversation its own fake API instance. A shared cache keyed by the instruction marker would mix runs in B because the marker is outside the cacheable input.
- Keep only the previous eligible prompt. Searching older turns could reuse a prefix that disappeared from the last request. Pass the full message list each time so the caller controls where the developer message goes.
- Use one whitespace-separated marker per repeat in the inventory test. This keeps the shared instruction file unchanged and makes the extra input token explicit.
- Use decimal dollars and keep sub-cent precision. Binary floats can introduce rounding errors, and rounding each request to cents would hide small changes.
- Pass the price table into the calculator instead of embedding rates. This keeps settings as the single source of prices. Reject invalid counts instead of silently correcting them so accounting errors surface in tests.
- Build a one-word marker from the seed, setup, scenario and repeat. Random identifiers would make reruns harder to reproduce. Sort scenario files so filesystem order cannot change the log.
- Replace the JSON Lines file on each run. Appending would mix experiments. Store USD costs as decimal strings to preserve exact amounts through JSON without converting to binary floats.
- Read the saved request log instead of replaying the experiment for the report. This keeps the comparisons tied to the records readers can inspect.
- Compare unrounded costs against a configurable percentage. Rounding before the comparison could hide a small breach. Exactly the limit passes.
- Show changes in hit rates as percentage points rather than relative percentages so the differences can be read directly from the rates.
