# Draft decisions for the author to rewrite

- Use Python's standard library and JSON files. A database and external test framework would add setup work for three small scripts.
- Use four setups instead of three. D lets us compare models with corrected code held constant. A to C changes two things and only describes the overall outcome.
- Store each reply once instead of generating it. All setups can replay identical messages. Use seed 42 and three repeats to check isolation, with no statistical claims.
- Count whitespace-separated words instead of using a model tokenizer. This approximation keeps the threshold easy to check. Keep the shared instruction body separate so the runner can prepend a repeat marker later.
- Include a long inventory review alongside two short scripts. Short scripts alone could hide a bug that disables all caching in B. Isolate each conversation's cache because B excludes the instruction marker.
- Share one price table instead of guessing older rates. The older price is an unconfirmed placeholder. Use the supplied newer rates for this simulation.
- Report both hit rates including first turns. A request hit alone cannot show how much input was reused, so the primary measure is cached tokens divided by total input tokens.
