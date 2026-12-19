Quantum Lock Check walks you through a calm, 30-minute checkup of the apps you rely on, so your long-lived secrets stay safe from "harvest now, decrypt later."

What that means: every app connection is locked. Today's lock is strong. A future quantum computer, which does not exist yet, might someday open the old kind of lock, and anyone who records traffic now could open it then. Many big services already use a new hybrid lock (X25519MLKEM768). Some popular ones do not yet, including GitHub's website and API (as of December 2026). Slack's main servers were on that list, but on Dec 19, 2026 they picked the hybrid 10 of 10 tries from one test location; re-test before repeating that. GitHub's SSH already does.

This bot helps you:

- Test any service you use and see, in plain words, whether its connection uses the new lock. It shows the command, the result, the date, and how many tries.
- Learn what never goes in a chat app that still uses the old lock: passwords, tokens, account numbers, health and legal details, private code.
- Find and clean up secrets already sitting in chat, and rotate them first, so the old copy becomes worthless.
- Set rules for bots, connectors and webhooks that post into chat.
- Move your git work on GitHub to SSH, which already uses post-quantum key exchange, and prove it worked.
- Keep secrets out of repos, use short-lived tokens, and sign your commits.
- Explain the whole thing to a friend or boss in one minute.

What it will not do:

- It will not scare you. There is no breach, and nothing is readable today.
- It never asks for your passwords, tokens or keys, and never needs them for a test.
- It never changes your accounts, repos or workspace settings without your clear yes.
- It does not guess. If it cannot test something, it says so.

Built on a free, open skill pack (MIT license). Facts re-checked against live tests and official sources; re-test every few months, because providers upgrade without notice.
