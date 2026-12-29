# post-quantum-hygiene

[![lint](https://github.com/RandoBrandopocalypse/post-quantum-hygiene/actions/workflows/lint.yml/badge.svg)](https://github.com/RandoBrandopocalypse/post-quantum-hygiene/actions/workflows/lint.yml)

**Status:** v1.4 (Dec 28, 2026), the latest tagged release. v1.3 (Dec 19, 2026) came before it. v1.1 (Dec 5, 2026) was the first. The facts were first tested Dec 2, 2026. Slack hosts were re-tested Dec 12 and Dec 19, 2026, from one location on those nights; re-test first. The live checks are run by hand.

I'm a non-coder architect directing AI builders, and I built this pack that way: every claim is tested or labeled, and anything I did not measure says so.

Free skills (and a bot template draft) that help anyone check which of their apps use post-quantum key exchange, and keep secrets out of the ones that do not yet. "Quantum hygiene" is the pack's name, not a promise: nothing here makes anything "quantum-safe".

## The facts in 5 lines (first tested Dec 2, 2026; Slack hosts re-tested Dec 19, 2026)

1. GitHub's website and API use classical key exchange only (X25519). Post-quantum HTTPS on GitHub is not announced yet. On Dec 2, 2026, Slack's main servers (slack.com, app.slack.com, api.slack.com, hooks.slack.com) were classical only too. **Update, Dec 12, 2026:** Slack is now partway there. From my test location those servers picked the post-quantum hybrid in 2 to 4 of 10 tries, and wss-primary.slack.com (real-time) picked it 10 of 10. Treat Slack as mixed, not upgraded, until every try comes back hybrid (evidence/slack-recheck-2026-12-12.txt). **Update, Dec 19, 2026:** every try came back hybrid. From my test location, slack.com, app.slack.com, api.slack.com, hooks.slack.com, edgeapi.slack.com, wss-primary.slack.com and files.slack.com each picked the post-quantum hybrid 10 of 10 times, and curl agreed 5 of 5. That is one location on one night, and I found no Slack announcement, so re-test before relying on it (evidence/slack-recheck-2026-12-19.txt).
2. Credit to GitHub: its SSH already offers post-quantum hybrid key exchange (mlkem768x25519-sha256), per GitHub's changelog; I could not measure it. Google, Cloudflare, Vercel, Discord, GitLab.com, X, Notion and Linear already use the hybrid on the HTTPS hosts I tested. The Microsoft Teams hosts I tested showed classical key exchange from my test location on Dec 2, 2026.
3. I know of no public breach tied to this. The concern is traffic recorded today and opened years from now.
4. The risk is "harvest now, decrypt later": traffic recorded now could be opened by a future quantum computer, which does not exist yet.
5. So: keep anything that must stay secret for years out of classical-only apps, rotate what is already there, and use SSH for git.

Is the new key exchange slower? Chrome measured a 4% median increase in handshake time on desktop (May 23, 2024). It said that was not noticeable in everyday desktop metrics, and was more noticeable on slower mobile links. Cloudflare cites the same 4% figure (Oct 28, 2025). The extra cost is a little more data in the handshake, not slower math. I did not measure this myself. Details in FACTS.md.

I did not discover this; several independent scanners listed github.com and slack.com as classical before me (see SOURCES.md). This pack is the user-side guide: what to keep off those connections, and how to check for yourself.

Full fact check with labels: [FACTS.md](FACTS.md). Every source: [SOURCES.md](SOURCES.md).

## Why now

On December 2, 2026, the Office of the National Cyber Director, NSA, and CISA issued a joint statement: recent advances in frontier models have implications for cryptography, but their current assessment is that those advances "do not present an immediate and widespread threat" to cryptography now in use, even as government and industry should "expeditiously upgrade" digital infrastructure and further accelerate the post-quantum cryptography transition that Executive Order 14412 already aimed to accelerate. The same day, NSA advised National Security Systems owners, operators, and vendors to accelerate that transition and to "implement mitigations now," and a group of major technology companies published a short statement supporting U.S. government guidance to move to the NIST Post-Quantum Cryptography standards "as soon as possible." Those standards are already published: FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), and FIPS 205 (SLH-DSA) as of August 13, 2024, with NIST's final transition report (IR 8547) in October 2026. None of this changes the pack's measured facts or its advice: keep long-lived secrets off classical-only connections such as GitHub HTTPS, and use SSH for git. (When this was written on Dec 2, 2026, Slack's main servers were classical only too. On Dec 19, 2026 they picked the hybrid 10 of 10 times from my test location; see fact 1.) Turning on post-quantum key exchange where it is available adds a small cost to the connection handshake; I did not measure that cost myself (see the Chrome and Cloudflare figures above).

## Skills

| Skill | Use it when |
|---|---|
| [quantum-hygiene-router](skills/quantum-hygiene-router/SKILL.md) | Start here. Picks the right skill. |
| [harvest-now-decrypt-later](skills/harvest-now-decrypt-later/SKILL.md) | Explain the risk calmly to anyone. |
| [quantum-safe-check](skills/quantum-safe-check/SKILL.md) | Test whether any service's connection uses post-quantum key exchange. Includes `scripts/pq-check.sh`. |
| [slack-quantum-hygiene](skills/slack-quantum-hygiene/SKILL.md) | What never goes in Slack, cleanup, bot and webhook rules. |
| [github-quantum-hygiene](skills/github-quantum-hygiene/SKILL.md) | SSH remotes, secrets out of repos, tokens, commit signing. |

Each skill is a plain `SKILL.md` that any AI assistant (or a person) can follow.

## Quick test

```bash
./skills/quantum-safe-check/scripts/pq-check.sh slack.com github.com gitlab.com
```

Needs OpenSSL 3.5 or newer (`openssl version`). Older tools, including many curl builds and the curl built into macOS, cannot offer the new key exchange and will show "classical" for every site, which proves nothing. No login and no message is sent; the connection handshake still reveals the hostname you test.

## Bot template (draft)

[bot/](bot/): name ideas, description and instructions for an assistant that walks a user through the checkup.

## Tests

`tests/run-tests.sh` runs every command in the skills, using throwaway keys and repos. Some tests check today's facts (for example "github.com is classical"). If one of those fails later, the provider probably upgraded. Re-test and update the facts.

Three checks run in CI without any network: `tests/lint.py` (skill structure, links, FACTS.md section numbers, and that the README status line and facts heading name the latest FACTS.md update date), `tests/test-pq-check.sh` (`pq-check.sh` against a stubbed `openssl`), and `tests/test-verify-peer-cert.py` (T11 verifies github.com against current public CA roots, not by matching an issuer name). The live suite is not in CI, because it makes real connections and its results change when a provider upgrades.

## Limits

- Results come from one network location. Other regions or servers can answer differently; run the tests yourself.
- This covers data in transit only, and key exchange only. Certificates and signatures are still classical everywhere; that is a separate, later step.
- Not legal or compliance advice.

## License

MIT. See [LICENSE](LICENSE).
