---
name: quantum-hygiene-router
description: >-
  Start here for anything about post-quantum connections, harvest-now-decrypt-
  later, or keeping Slack and GitHub data safe before they upgrade. Picks the
  right skill and the order to run them.
---
# Quantum hygiene: start here

JOB: Route the question to the right skill, in the right order, and keep the message calm and accurate.

PICK ONE

- "What is this? Am I hacked?" -> harvest-now-decrypt-later
- "Is my connection to X quantum-safe?" -> quantum-safe-check
- "What can I post in Slack / Teams / chat?" or bots and webhooks in chat -> slack-quantum-hygiene
- "Is my code on GitHub safe? Should I use SSH?" -> github-quantum-hygiene

FULL CHECKUP (in order, about 30 minutes)

1. Explain in one minute (harvest-now-decrypt-later).
2. Test the user's own list of services (quantum-safe-check). Write down host, result, date.
3. For each classical-only service the user puts sensitive things in, apply the matching hygiene skill.
4. Rotate any secret found in chat or a repo. Rotation first, cleanup second.
5. Set a reminder to re-test every 3 months. Providers upgrade without notice.

FACTS AS OF DEC 19, 2026 (re-test before repeating them)

- Classical only: github.com, api.github.com (HTTPS); teams.microsoft.com.
- Slack main hosts, history: mixed (some tries hybrid, some classical) on Dec 12, 2026: slack.com, app.slack.com, api.slack.com, hooks.slack.com, edgeapi.slack.com.
- Hybrid post-quantum key exchange: GitHub SSH (GitHub's official changelog, Sep 22, 2026, enabled Oct 14, 2026; credit to GitHub), slack.com, app.slack.com, api.slack.com, hooks.slack.com, edgeapi.slack.com, files.slack.com, wss-primary.slack.com (each 10 of 10 tries, Dec 19, 2026, one network location), objects.githubusercontent.com, gitlab.com, discord.com, x.com, api.x.com, www.notion.so, api.notion.com, linear.app, api.linear.app, www.google.com, cloudflare.com, vercel.com.
- GitHub HTTPS post-quantum: not announced yet. Slack: no announcement found.
- Sources: SOURCES.md in this pack.

ALWAYS

- Say "post-quantum key exchange", not "quantum-safe", about any service.
- Do not claim to have discovered this. Independent scanners listed it first.
- Say what was tested, when, and from where. One network location can differ from another.
- Say what is NOT true: no breach, not readable today, needs a future quantum computer.

STOP

- No secrets in chat, ever, including "to check" them.
- No changes to someone's accounts, repos or workspace settings without their yes.
