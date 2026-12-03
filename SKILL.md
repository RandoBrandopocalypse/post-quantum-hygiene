---
name: pqc-safe-connections
description: >-
  Start here for the quantum-safe connections pack: check which apps use
  post-quantum key exchange, and keep long-lived secrets out of connections
  that still use classical key exchange. Especially for Slack and GitHub.
  Do not claim a breach, say a service is insecure, or call a service
  quantum-safe.
---
# Quantum-safe connections pack

"Quantum-safe" is only this pack's name. Every claim says "post-quantum key exchange" or "hybrid (X25519MLKEM768)". Nothing here promises safety against every future advance.

Start with `skills/quantum-hygiene-router/SKILL.md`. Then use:

- `skills/harvest-now-decrypt-later/SKILL.md` to explain the risk calmly
- `skills/quantum-safe-check/SKILL.md` to test a connection (includes `scripts/pq-check.sh`)
- `skills/slack-quantum-hygiene/SKILL.md` for chat, bots, and webhooks
- `skills/github-quantum-hygiene/SKILL.md` for git over SSH, tokens, and repos

Facts, labels, and sources are in `FACTS.md` and `SOURCES.md` in this folder. Read them before repeating a vendor status. If a fact is not on the sheet, say the status is unknown.

## Framing (do not drop)

- There is no breach. Today's traffic is not readable today. This finding is about key exchange in transit, not data at rest.
- Do not claim to be first. Independent scanners listed github.com and slack.com as classical before this pack.
- Credit GitHub: SSH already offers post-quantum hybrid key exchange on github.com, except GitHub Enterprise Cloud's U.S. data-residency region. GitHub HTTPS post-quantum key exchange is not announced yet.
- X, Notion, and Linear may be named only as the fact sheet lists them: the HTTPS hosts tested on December 2, 2026 (api.x.com, x.com, api.notion.com, www.notion.so, api.linear.app, linear.app) used X25519MLKEM768.
- A weekly tracker found 60.7% of the top-10,000 sites it could measure (4,465 of 7,359) using the hybrid in 2026-W49. So roughly 4 in 10 do not. Say it that way, with the source on the fact sheet.
- A bot or connector that talks to Slack uses the same servers as any other client. It is not a special weakness.

## Stop

- Never say a service is insecure, was hacked, or that data at rest is at risk.
- Never give a year when a large quantum computer will arrive. Quote a sourced range, or say nobody knows.
- Do not invent a vendor status, a speed claim, or a first-discovery claim that is not on the fact sheet.
