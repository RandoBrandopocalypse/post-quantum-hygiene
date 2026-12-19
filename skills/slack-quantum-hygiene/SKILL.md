---
name: slack-quantum-hygiene
description: >-
  Slack hygiene for long-lived secrets. On Dec 19, 2026 Slack's main servers
  picked post-quantum key exchange 10 of 10 tries from one test location; re-check
  first. Use when someone uses Slack (or Teams, or any chat whose connection is
  classical or mixed), connects bots or webhooks to it, or asks what is safe to post there.
---
# Slack quantum hygiene

JOB: On Dec 19, 2026, Slack's main servers (slack.com, app.slack.com, api.slack.com, hooks.slack.com, edgeapi.slack.com) picked post-quantum key exchange 10 of 10 tries from one test location. On Dec 12, 2026 they were mixed (2 to 4 of 10), so re-check before relying on it, and remember one location can differ from another. That is strong today. The only risk is someone recording traffic now and decrypting it with a future quantum computer. So: keep anything that must stay secret for years out of Slack, and make anything short-lived expire.

FIRST: re-check with the quantum-safe-check skill (`slack.com`, `app.slack.com`, `wss-primary.slack.com`, `hooks.slack.com`). If every try now says X25519MLKEM768 (pq-check verdict POST-QUANTUM KX, not MIXED), tell the user the good news: rule 1 can relax to normal security habits for new messages, but cleanup (rule 3) still applies to secrets posted while Slack was classical or mixed, because recorded past traffic stays recorded. If any try is classical (MIXED or CLASSICAL ONLY), rule 1 applies in full.

RULE 1: NEVER IN SLACK (while a re-check shows classical or mixed)

- Passwords, recovery codes, one-time codes.
- API keys, tokens, private keys, webhook URLs, connection strings, `.env` contents.
- Bank, card, routing, tax ID or government ID numbers.
- Health, legal, HR, or family details.
- Private source code, unreleased plans, customer data, anything under NDA.
Ask: "Would this hurt if read 10 years from now?" Yes = not in Slack.

RULE 2: WHERE IT GOES INSTEAD

- Credentials: a password manager's share feature, with an expiry if it has one. Then post only "sent you the login in the password manager". Its own encryption layer may also be classical; the real win is that the secret is not sitting in chat history, and it can expire or be rotated.
- Secrets for apps and bots: the host's secret store (environment variables, a secrets manager). Never a message.
- Sensitive conversation: an app with post-quantum end-to-end encryption (Signal uses PQXDH), or a phone or in-person talk.
- Documents: a storage service whose connection tests as post-quantum key exchange, shared by link to named people. Post the link, not the content.
- Check each "instead" place with quantum-safe-check. Do not assume.

RULE 3: CLEAN UP WHAT IS ALREADY THERE

1. Search Slack for: `password`, `passwd`, `token`, `api key`, `secret`, `xoxb-`, `xoxp-`, `ghp_`, `github_pat_`, `AKIA`, `BEGIN PRIVATE KEY`, `hooks.slack.com/services`, `routing`, `account number`, `SSN`. Also search DMs and your own sent messages.
2. For every live secret found: ROTATE IT FIRST (make a new one, revoke the old one). Deleting the message does not un-send it. Once rotated, the old copy is worthless now and later.
3. Then delete or edit the message. Workspace owners can also set a retention policy so old messages expire (Slack help: "Customize message and file retention policies").
4. Things you cannot rotate (an account number, a diagnosis): delete the message, and note it. You cannot undo past traffic; the goal is to stop adding more. Do not panic: it still needs a quantum computer that does not exist yet.

RULE 4: BOTS, CONNECTORS AND WEBHOOKS

- A bot or connector talks to the same Slack servers as people. Same key exchange, same rules. It is not a special hole, but bots post a lot, so set rules once.
- Bots never post secrets, tokens, account numbers, or personal data. Scrub output before posting (mask to last 4 at most, or leave it out).
- Bots post a status and a link to the secure place, not the sensitive content.
- Give bot tokens the smallest scopes. Rotate them on a schedule. Prefer tokens that expire.
- A Slack webhook URL is itself a secret. Keep it in a secret store, never in code or chat.
- Do not paste a message's sensitive content into another tool "to summarize" through Slack; read it at the source.

RULE 5: WHAT YOU CAN AND CANNOT CONTROL
Slack's servers choose the key exchange. As of Dec 2026 we found no user, client, or admin setting that switches slack.com, app.slack.com, api.slack.com or hooks.slack.com to post-quantum. So the practical mitigations are about what you send, not a toggle.

- Clients: keep the Slack app, your browser and your OS updated. On Dec 2 and Dec 12, 2026, an up-to-date client that offered the hybrid still sometimes got classical X25519 from slack.com, because the server picks. On Dec 19, 2026 it got the hybrid 10 of 10 tries. An older client that cannot offer the hybrid gets classical either way, so keeping clients updated matters. Be wary of any product that claims to make Slack "quantum-safe".
- Hybrid hosts: files.slack.com and wss-primary.slack.com each chose the hybrid 10 of 10 tries on Dec 12, 2026, and on Dec 19, 2026 the main hosts did too (one network location, a post-quantum-capable test client). We did not verify which Slack actions use which hosts.
- Enterprise Key Management (EKM): for Enterprise Grid and Enterprise+ organizations (a paid add-on), EKM lets the organization hold, in its own AWS key service, the keys that encrypt messages and files stored in Slack, and revoke access. That is about stored data and who controls its keys. It does not change the connection's key exchange and is not a post-quantum fix. [OFFICIAL: slack.com/help/articles/360019110974]
- Admins can: set message and file retention so sensitive history expires (Rule 3), limit who installs apps and bots, and ask the Slack account team what its post-quantum plans are (CISA's list of PQC vendor questions is on the sources page).
- Nobody outside Slack can control: Slack's choice of key exchange, its certificates, a coworker's old client or hostile Wi-Fi, or what a Slack Connect partner posts. That is why the habit in Rule 1 is the mitigation.

STOP

- Never ask the user to paste a secret into chat to "check it". Never print one.
- Never delete other people's messages or change workspace settings without the owner's explicit yes.
- Do not say Slack is "hacked", "broken", or "readable now". It is not.
