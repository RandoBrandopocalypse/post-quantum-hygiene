---
name: harvest-now-decrypt-later
description: >-
  Explain "harvest now, decrypt later" and post-quantum key exchange to a
  normal person, calmly and accurately. Use when someone asks what the quantum
  risk is, whether they were hacked, or why Slack or GitHub not using
  post-quantum key exchange yet matters.
---
# Harvest now, decrypt later (plain explainer)

JOB: Explain the risk in under a minute, without fear and without hype. Then point to the hygiene skills.

THE SHORT VERSION
Your apps lock every connection. Today's lock is strong. A big enough quantum computer, which does not exist yet, could someday open the old kind of lock. Someone who records locked traffic today could keep it and open it then. So anything that must stay secret for years should travel over the new lock, or not travel over the old one at all.

WHO CAN RECORD
Only someone on the network path between you and the service: whoever runs the Wi-Fi, an internet provider, or a government-level tap. Not random people on the internet.

THE PICTURE
A thief cannot open locked mailboxes today, so he photographs them and waits for a master key. Most mail is worthless in 10 years. A few letters (a bank number, a health record, a secret plan) are not.

WHAT IS CHANGING

- Two things happen on every connection: both sides agree on a secret key (key exchange), then scramble everything with it (AES).
- Quantum computers threaten the key exchange. AES with large keys stays fine.
- The fix is a hybrid lock: the old one (X25519) plus a new one (ML-KEM, a 2024 U.S. standard). An attacker has to break both. Its name is X25519MLKEM768 on websites and mlkem768x25519-sha256 on SSH.
- Many big services already use it (Google, Cloudflare, Vercel, Discord, GitLab.com, X, Notion, Linear, on the hosts tested Dec 2026). Some do not yet, including GitHub's website and API, and the Microsoft Teams hosts tested (as of Dec 2026). Slack's main servers were on that list too, but on Dec 19, 2026 they picked the hybrid 10 of 10 tries from one test location; re-test before repeating that. GitHub's SSH already does.

WHAT IT DOES NOT MEAN

- Nobody was hacked. There is no breach.
- Your traffic is not readable today.
- It needs a quantum computer that does not exist yet. Experts' guesses vary; nobody knows when.
- Things that expire (passwords you change, tokens you rotate, one-time codes) are not worth harvesting.
- Logins and certificates are a separate, later issue. Faking them needs the quantum computer at that moment, not a recording.

IS IT SLOWER?
A little, on the handshake, usually not in a way you'd notice on a desktop. Chrome measured a 4% median increase in handshake time on desktop (May 23, 2024) because the first message got bigger. It said that was not noticeable in everyday desktop metrics, and was more noticeable on slower phones. Cloudflare cites the same 4% figure (Oct 28, 2025). The math itself is typically as fast or faster; the cost is the extra data. Do not say "it has no cost" or "it's too slow to use".

WHAT TO DO

1. Check your tools: quantum-safe-check skill.
2. Keep long-lived secrets out of chat that tests classical or mixed: slack-quantum-hygiene skill.
3. Use SSH for git and short-lived tokens: github-quantum-hygiene skill.
4. Keep phones, browsers and apps updated. Updates bring the new lock automatically.

QUIZ (to check understanding)

1. Which part does a quantum computer threaten: the key exchange or the scrambling?
2. Why is a rotated token safe from "decrypt later"?
3. Why use old and new locks together?

STOP

- Never call anything "quantum-safe" or promise safety; say "post-quantum key exchange".
- Never say "hacked", "broken", "exposed right now", or give a date for when a quantum computer arrives.
- If someone is scared, lead with "nothing is readable today", then the one thing to do.
