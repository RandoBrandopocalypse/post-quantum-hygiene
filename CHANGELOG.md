# Changelog

Dates are America/Chicago.

## v1.2 — 2026-12-18 (published)

What changed: Slack has started rolling out post-quantum hybrid key exchange (X25519MLKEM768). In a Dec 12, 2026 re-check, slack.com, app.slack.com, api.slack.com, hooks.slack.com and edgeapi.slack.com picked the hybrid in 2 to 4 of 10 tries each, and wss-primary.slack.com picked it 10 of 10. README.md, FACTS.md (new section 0, Dec 2 results kept as history), the router skill and the Slack skill now say Slack is mixed, not classical only, and the Slack skill says to relax its rules only when every try is hybrid. Raw output is in evidence/slack-recheck-2026-12-12.txt.

Why: the pack's own test T2 failed on Dec 12, 2026 because slack.com sometimes answered with the hybrid. The README said that a failing fact test means the provider probably upgraded. T2 and T8 now accept a mixed Slack result. GitHub HTTPS is unchanged (0 of 10, classical).

Review fixes before publishing (Dec 18, 2026): a Gemini review of this branch found two leftovers. Rule 5 of the Slack skill still gave wss-primary.slack.com as 2 of 10 from the Dec 2 check; it now says 10 of 10, matching the Dec 12 re-check. Test T8 accepted CLASSICAL ONLY, MIXED, or POST-QUANTUM KX for slack.com, so it would still pass if slack.com went back to classical only. T8 now passes only on MIXED or POST-QUANTUM KX for slack.com.

Checks: see RELEASES.md. No Slack announcement was found; the rollout is measured from one location only.

Release: https://github.com/RandoBrandopocalypse/post-quantum-hygiene/releases/tag/v1.2

## v1.1 — 2026-12-05 (published)

v1.1 is the first tagged release: https://github.com/RandoBrandopocalypse/post-quantum-hygiene/releases/tag/v1.1

What changed: a short "Why now" section in README.md and matching official-source entries in SOURCES.md. The new text records the December 2, 2026 U.S. government joint statement (Office of the National Cyber Director, NSA, and CISA), NSA's same-day advice that National Security Systems owners, operators, and vendors "implement mitigations now," an industry statement supporting a move to the NIST post-quantum cryptography standards "as soon as possible," and the already-published NIST standards (FIPS 203, 204, and 205, August 13, 2024) plus NIST IR 8547 (final, October 2026). Skills, tests, and the bot template are unchanged.

Before release, the Why now sentence was corrected so Executive Order 14412 is described as already aiming to accelerate a post-quantum cryptography transition, not as the start of that transition (NIST FIPS 203, 204, and 205 were published August 13, 2024). The SOURCES.md section heading now says "official and industry sources," because the industry statement and the Cloudflare blog are not government guidance.

Why: official public guidance from the same week as the v1.0 fact pack. It does not change the measured Slack and GitHub HTTPS results or the pack's advice.

Checks: tests/run-tests.sh gave pass=20, fail=0, skip=1. The skip is T10: live SSH key exchange to github.com could not be measured from my network (same limit as v1.0). Reviewed before release.

## v1.0 — 2026-12-03

Initial public release: five skills, bot template, fact sheet, sources, and tests. Published at https://github.com/RandoBrandopocalypse/post-quantum-hygiene (commit 851ba5fa004da1e45574e30d94e8e70a90adc020). Checks at publication: tests pass=20, fail=0, skip=1 (T10). Reviewed before release.
