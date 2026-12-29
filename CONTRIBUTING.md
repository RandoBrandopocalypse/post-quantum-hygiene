# Contributing

Corrections are the most useful contribution: a provider that now supports (or still lacks) post-quantum key exchange, a wrong command, or a claim that goes further than its source.

1. Open an issue or a pull request that says what changed and links the primary source (a vendor announcement, a standards document, or your own test output with the tool version).
2. Run the offline checks: `python3 tests/lint.py`, `bash tests/test-pq-check.sh`, and `python3 tests/test-verify-peer-cert.py`. They need no network.
3. `bash tests/run-tests.sh` makes live connections. A failure there often means a provider upgraded; say so in the pull request and update `FACTS.md` and `SOURCES.md` with the date.
4. Keep the tone plain: label anything unmeasured as unmeasured, and never write that the new key exchange has no cost.

By contributing you agree your change is released under the MIT license in `LICENSE`.
