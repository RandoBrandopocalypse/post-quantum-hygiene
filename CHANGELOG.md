# Changelog

Dates are America/Chicago.

## v1.4 — 2026-12-28 (prepared locally, not released)

What changed: on Dec 28, 2026, at 1:01 AM PST, github.com and api.github.com presented a Let's Encrypt certificate (issuer CN=YE2), valid from Dec 26, 2026. The chain verified to ISRG. Earlier evidence in this pack recorded Sectigo for github.com. Test T11 required the issuer string to contain "Sectigo", so the live suite failed T11 even though the certificate is from a public CA and TLS verification succeeded. T11 now accepts Sectigo or Let's Encrypt, and still fails for any other issuer. FACTS.md keeps the earlier Sectigo note and adds a dated Dec 28 update. Raw output is in evidence/github-cert-recheck-2026-12-28.txt.

Why: the nightly check found a failing test caused by a real certificate-issuer change, not by TLS inspection. GitHub HTTPS key exchange is unchanged: github.com and api.github.com stayed classical only, 0 of 10. Slack's seven hosts stayed post-quantum hybrid, 10 of 10.

Limits: one network location. No GitHub announcement about the certificate issuer was checked. Other network locations are UNMEASURED.

Checks: tests pass=18 fail=0 skip=1 (T18-T20 local sshd: environment skip, UNMEASURED); lint 0 problems; pq-check offline 7 passed, 0 failed; gitleaks 0; scrub-check hits unchanged reviewed false positives only (2 generic, 11 with blocklist); hard-bar 0; Gemini advisory review RELEASED (gemini-3.5-flash-lite), found the v1.4 fix correct and release-worthy; other network locations UNMEASURED.

## v1.3 — 2026-12-19 (published)

What changed: on Dec 19, 2026, at 3:02 AM CST, Slack's main hosts were no longer mixed. From one test location, slack.com, app.slack.com, api.slack.com, hooks.slack.com and edgeapi.slack.com each picked the post-quantum hybrid (X25519MLKEM768) 10 of 10 times by default and accepted a post-quantum-only handshake 10 of 10 times; wss-primary.slack.com and files.slack.com stayed at 10 of 10. A separate openssl check (10 tries per host) and curl (5 tries per host) agreed. README.md (fact 1 and the Why now note), FACTS.md (new section 0, earlier sections kept as history), the router skill, the Slack skill, the harvest-now skill, the bot template description and SOURCES.md now say so. Raw output is in evidence/slack-recheck-2026-12-19.txt.

Why: v1.2 said Slack was mixed (2 to 4 of 10 on Dec 12). The nightly check on Dec 19 found that out of date. GitHub HTTPS is unchanged (0 of 10, classical).

Limits kept in the text: one network location, one night; the Dec 12 check was mixed; no Slack announcement was found. The Slack skill still says to re-check first, and cleanup still applies to secrets posted while Slack was classical or mixed, because recorded past traffic stays recorded. Before publishing, tests T2 and T8 were tightened: both now require slack.com to come back POST-QUANTUM KX from pq-check.sh and fail on MIXED, CLASSICAL ONLY or NO ANSWER, so a return to mixed Slack fails them. T2 used to make one handshake and accept either X25519 or X25519MLKEM768; it now runs pq-check.sh with 10 tries. Checked with a stubbed pq-check.sh: with slack.com MIXED, CLASSICAL ONLY or NO ANSWER, the new T2 and T8 both fail; with POST-QUANTUM KX, both pass.

Checks: tests pass=18 fail=0 skip=1 (T18-T20 local sshd: environment skip, UNMEASURED); lint 0 problems; pq-check offline 7 passed, 0 failed; gitleaks 0; scrub-check hits reviewed false positives only; Gemini advisory review RELEASED, found one leftover Slack line (fixed); other network locations UNMEASURED

## v1.2 — 2026-12-18 (published)

What changed: Slack has started rolling out post-quantum hybrid key exchange (X25519MLKEM768). In a Dec 12, 2026 re-check, slack.com, app.slack.com, api.slack.com, hooks.slack.com and edgeapi.slack.com picked the hybrid in 2 to 4 of 10 tries each, and wss-primary.slack.com picked it 10 of 10. README.md, FACTS.md (new section 1, Dec 2 results kept as history), the router skill and the Slack skill now say Slack is mixed, not classical only, and the Slack skill says to relax its rules only when every try is hybrid. Raw output is in evidence/slack-recheck-2026-12-12.txt.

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
