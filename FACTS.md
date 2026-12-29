# FACTS: Slack, GitHub and post-quantum key exchange (fact check, Dec 2-3, 2026)

Wording rule: "quantum-safe" is only the pack's name. Claims say "post-quantum key exchange" or "hybrid (X25519MLKEM768)", never "quantum-safe", because no one can promise safety against every future advance.

Probes run from one Linux box between 11:13 PM and 11:24 PM CT on Wed Dec 2, 2026.
Tools: OpenSSL 3.5.9, Node v24.22.1 (OpenSSL 3.5.9), curl 8.14.1, OpenSSH 10.0p2.
Raw output: evidence/ (node-probe.txt, node-probe-xnl.txt, openssl-probe.txt, openssl-probe-xnl.txt, tally.txt, ssh-probe.txt).

Labels:

- [LIVE] measured by us tonight, raw output in evidence/.
- [OFFICIAL] the company's own page, fetched tonight.
- [3RD] an independent scanner or report, not the company.
- [UNVERIFIED] I could not confirm it. Do not say it as fact.

Vantage-point caveat [LIVE]: probes were run from one network location. On Dec 2, 2026, the certificates returned belonged to the real public services (Sectigo for github.com, Let's Encrypt for slack.com), so the TLS handshake was with the real service. A different region or edge server can answer differently. Update, Dec 28, 2026 [LIVE]: github.com and api.github.com returned a Let's Encrypt certificate (issuer CN=YE2, subject CN=*.github.com), valid from Dec 26, 2026, and the chain verified to ISRG (Verify return code 0). The earlier checks on Dec 2 and Dec 19, 2026 recorded Sectigo for github.com. This is a certificate issuer change, not a key-exchange change: the same night, github.com and api.github.com stayed classical only, 0 of 10 (evidence/github-cert-recheck-2026-12-28.txt).

---------------------------------------------------------------------

## 0. Update, Dec 19, 2026: Slack's main hosts picked the hybrid every try [LIVE]

Re-checked at 3:02 AM CST on Sat Dec 19, 2026, same kind of box, 10 tries per host. Raw output: evidence/slack-recheck-2026-12-19.txt.

| Host | Hybrid chosen by default (10 tries) | PQ-only accepted (10 tries) | Verdict |
|---|---|---|---|
| slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| app.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| api.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| hooks.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| edgeapi.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| wss-primary.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| files.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| github.com, api.github.com | 0/10 | 0/10 | CLASSICAL ONLY (unchanged) |

A separate openssl s_client check (10 default handshakes per Slack host) and curl (5 tries per host) also got X25519MLKEM768 every time. The slack.com certificate came from Let's Encrypt, a public CA. An independent daily tracker (apitracker.io/post-quantum/slack, read Dec 19, 2026) lists slack.com as accepting the hybrid on Dec 19. [3RD]

What this means: from one network location, Slack's main hosts now behave like the hybrid hosts. This is one location on one night, the Dec 12 check was mixed, and I found no Slack announcement, so re-test before repeating it. Past traffic sent while Slack was classical or mixed was still recorded as it was. The Dec 12 and Dec 2 results below are kept as history.

## 1. Update, Dec 12, 2026: Slack is rolling out the hybrid [LIVE]

Re-checked at 3:01 AM CST on Sat Dec 12, 2026, same kind of box, 10 tries per host. Raw output: evidence/slack-recheck-2026-12-12.txt.

| Host | Hybrid chosen by default (10 tries) | PQ-only accepted (10 tries) | Verdict |
|---|---|---|---|
| slack.com | 3/10 | 2/10 | MIXED |
| app.slack.com | 3/10 | 6/10 | MIXED |
| api.slack.com | 2/10 | 0/10 | MIXED |
| hooks.slack.com | 3/10 | 5/10 | MIXED |
| edgeapi.slack.com | 4/10 | 4/10 | MIXED |
| wss-primary.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| files.slack.com | 10/10 | 10/10 | POST-QUANTUM KX |
| github.com, api.github.com | 0/10 | 0/10 | CLASSICAL ONLY (unchanged) |

openssl and curl agree: slack.com chose X25519MLKEM768 in 3 of 10 openssl handshakes and 3 of 6 curl handshakes. What this means: some of Slack's servers now support post-quantum key exchange and some do not, so any one connection may or may not get it. I found no Slack announcement about this. Until every try is hybrid, the advice in slack-quantum-hygiene still applies. The Dec 2 results below are kept as the historical record.

## 2. Headline (what was true on Dec 2-3, 2026)

1. Slack's main web and API addresses (slack.com, app.slack.com, api.slack.com, hooks.slack.com) use classical key exchange only (X25519). Each refused a post-quantum-only handshake in 10 of 10 tries. edgeapi.slack.com also chose X25519 (1 try). [LIVE]
2. GitHub over HTTPS (github.com, api.github.com, codeload.github.com) uses classical X25519 only; each refused a post-quantum-only handshake 10 of 10 times. uploads.github.com and ghcr.io also chose X25519 (1 try each). [LIVE] Post-quantum HTTPS on GitHub is not announced yet (I found no announcement). [OFFICIAL: GitHub's PQ posts cover SSH only and say it "doesn't impact HTTPS access at all"]
3. Credit where due: GitHub over SSH already supports post-quantum hybrid key exchange (mlkem768x25519-sha256 since Oct 14, 2026; sntrup761x25519-sha512 since Sep 17, 2025) on github.com, except GitHub Enterprise Cloud's U.S. data-residency region. [OFFICIAL: GitHub Changelog, Sep 22, 2026, https://github.blog/changelog/2026-09-22-security-improvements-for-ssh/ ; earlier SNTRUP announcement Sep 15, 2025, https://github.blog/engineering/platform-security/post-quantum-security-for-ssh-access-on-github/] An independent write-up recorded a credential-free observation of github.com:22 on Oct 15, 2026: the server advertised and selected mlkem768x25519-sha256; host authentication was deliberately not completed. [3RD: https://www.postquantumfield.com/blog/pqc-vendor-support-matrix/] Outbound SSH from the probe network did not reach GitHub (ports 22 and 443), so a local probe cannot confirm the SSH key exchange. That is a limit of this vantage, not a lack of evidence. A try of the ssh-audit.com web scanner from the same network timed out with no result.
4. Some Slack and GitHub side-hosts already use the new hybrid: files.slack.com (10/10), objects.githubusercontent.com (10/10), raw.githubusercontent.com. [LIVE] wss-primary.slack.com (Slack's real-time connection) picked the hybrid 2 of 10 times by default, so some of its servers support it, but most did not. [LIVE] An independent scorecard measured it as classical. [3RD]
5. Slack and GitHub are not alone. Microsoft Teams hosts are also classical (teams.microsoft.com and teams.cloud.microsoft chose secp521r1; teams.microsoft.com refused a post-quantum-only offer tonight) [LIVE]. Discord, GitLab.com, X (x.com, api.x.com), Notion (www.notion.so, api.notion.com), Linear (linear.app, api.linear.app), Vercel, Cloudflare and Google already use the hybrid on the hosts I tested [LIVE]. Independent scorecards disagree with each other about other vendors by host and date, so I only name hosts I tested myself.
6. This is not a first discovery. Several independent scanners and blogs already list github.com and slack.com as classical (four are linked in SOURCES.md; my wider search counted at least 8). What this pack adds: a free, checkable guide for people who use Slack and GitHub.

## 3. What is NOT true (say this every time)

- There is NO breach. Nothing here means anyone's Slack or GitHub data has been read.
- Today's traffic is NOT readable today. X25519 with AES is strong against every computer that exists now.
- The risk needs a future, large quantum computer (a "CRQC"). None exists. Public estimates vary widely; OpenSSH's own page cites "5-20 years, with many observers expecting them to arrive in the mid-2030s". [OFFICIAL: openssh.com/pq.html]
- The risk is "harvest now, decrypt later": someone who can record your traffic today keeps it until that computer exists. Recording needs a spot on the network path (Wi-Fi operator, internet provider, backbone tap), not just any stranger online. It only matters for things that are still secret years from now.
- Short-lived things (a token you rotate, a password you change, a one-time code) lose their value long before such a computer could exist. Long-lived things (account numbers, health details, private source code, trade secrets, legal matters) are what to protect.
- This is about the connection's key exchange. Slack and GitHub still encrypt the traffic and encrypt stored data. Slack says it uses TLS 1.2+ and AES-256 in transit and FIPS 140-2 encryption at rest. [OFFICIAL: slack.com security page]
- Certificates and signatures (proving who you are talking to) are classical everywhere, including on services that use the hybrid. That is a separate, later problem with no "record now" attack. [OFFICIAL: openssh.com/pq.html FAQ; 3RD: pqprobe found no post-quantum certificate on any host]
- "Not post-quantum" is common: one weekly tracker found 60.7% of the top-10,000 sites it could measure (4,465 of 7,359) using the hybrid in 2026-W49 (week from Nov 30), so roughly 4 in 10 do not. [3RD: Quantum Aether tracker, re-read live 11:23 PM CT Dec 2] https://ather-quantum.com/adoption
- Is post-quantum key exchange slower? The math itself is typically as fast as, or faster than, today's X25519. The extra data is small but real. Chrome measured a 4% median increase in TLS handshake time on desktop when it rolled out the hybrid, because the first handshake message grew enough to split across two packets. Chrome said that was not noticeable in Core Web Vitals on desktop, and was more noticeable on slower mobile links. [OFFICIAL: Chromium Blog, May 23, 2024, https://blog.chromium.org/2024/05/advancing-my-amazing-bet-on-asymmetric.html , measured on the Kyber-draft hybrid, which is the same size class as today's X25519MLKEM768] Cloudflare cites the same 4% figure and the extra about 1.2 kB client-to-server and 1.1 kB server-to-client. [OFFICIAL: Cloudflare Blog, Oct 28, 2025, https://blog.cloudflare.com/pq-2025/] I did not measure this myself.

## 4. Live probe results [LIVE]

Default offer = what a normal up-to-date client gets (offers hybrid + classical; server picks).
PQ-only = I offered ONLY X25519MLKEM768; success means the server can do it.

| Host | Default offer, server chose | Hybrid chosen (10 tries) | PQ-only accepted (10 tries) |
|---|---|---|---|
| slack.com (Dec 2; see section 1 for Dec 12) | X25519 | 0/10 | 0/10 |
| app.slack.com | X25519 | 0/10 | 0/10 |
| api.slack.com | X25519 | 0/10 | 0/10 |
| edgeapi.slack.com | X25519 | (1 Node try) | not run |
| hooks.slack.com (webhooks) | X25519 | 0/10 | 0/10 |
| wss-primary.slack.com (real-time) | X25519 mostly | 2/10 | 0/10 (1/6 in an earlier run) |
| files.slack.com | X25519MLKEM768 | 10/10 | 10/10 |
| github.com | X25519 | 0/10 | 0/10 |
| api.github.com | X25519 | 0/10 | 0/10 |
| codeload.github.com | X25519 | 0/10 | 0/10 |
| uploads.github.com, ghcr.io | X25519 | (1 Node try) | not run |
| objects.githubusercontent.com | X25519MLKEM768 | 10/10 | 10/10 |
| raw.githubusercontent.com | X25519MLKEM768 | (1 Node try) | not run |
| gitlab.com | X25519MLKEM768 | (1 try each tool) | yes |
| discord.com, gateway.discord.gg | X25519MLKEM768 | (1 try each tool) | yes (discord.com) |
| teams.microsoft.com, teams.cloud.microsoft | secp521r1 (Node), classical | (1 try) | no |
| login.microsoftonline.com | secp384r1 | (1 try) | not run |
| vercel.com, www.google.com, cloudflare.com | X25519MLKEM768 | (1 try) | (vercel via curl: yes) |
| api.x.com, x.com | X25519MLKEM768 | (1 Node try each, 11:23 PM) | yes (api.x.com) |
| api.notion.com, www.notion.so | X25519MLKEM768 | (1 Node try each, 11:23 PM) | yes (api.notion.com) |
| api.linear.app, linear.app | X25519MLKEM768 | (1 Node try each, 11:23 PM) | yes (api.linear.app) |

Tool caveat: a test is only meaningful if the tool can offer the hybrid. OpenSSL, curl and Node must be built on OpenSSL 3.5 or newer. Many curl builds, including the one built into macOS, will show classical even for sites that support the hybrid. Any user check must state this requirement and check the version first.

Cross-checks: Node `getEphemeralKeyInfo()`, `openssl s_client`, and `curl -v` agree on every host tested by more than one tool. curl on slack.com: `TLSv1.3 / TLS_AES_256_GCM_SHA384 / x25519`. curl on github.com: `x25519`. curl on vercel.com: `X25519MLKEM768`.

SSH method: GitHub SSH was not confirmed from the probe network. `ssh -T -l git github.com` and `ssh -T -p 443 -l git ssh.github.com` did not complete (outbound SSH did not reach GitHub); no SSH key exchange was measured directly. My client (OpenSSH 10.0p2) offers `mlkem768x25519-sha256` first by default (`ssh -G github.com`). A POST to the ssh-audit.com web scanner (`https://www.ssh-audit.com/api/server_audit`, target github.com port 22) timed out after 30 seconds with no body. The claim therefore rests on GitHub's official changelog (enabled Oct 14, 2026) plus the Oct 15, 2026 external observation above. A second third-party write-up reported sntrup761x25519-sha512 from an older client on Oct 26, 2026 [3RD: termique.app].

## 5. Official statements found

- GitHub SSH, ML-KEM: "We're additionally supporting the post-quantum key exchange method mlkem768x25519-sha256 for SSH sessions on github.com and GitHub Enterprise Cloud with Data Residency, except for the U.S. region." Enabled Oct 14, 2026. "If your Git remotes start with https://, nothing here will affect you." [OFFICIAL] https://github.blog/changelog/2026-09-22-security-improvements-for-ssh/
- GitHub SSH, earlier: sntrup761x25519-sha512 from Sep 17, 2025; "This only affects SSH access and doesn't impact HTTPS access at all." U.S. region excluded because "Only FIPS-approved cryptography may be used within the US region." [OFFICIAL] https://github.blog/engineering/platform-security/post-quantum-security-for-ssh-access-on-github/
- GitHub HTTPS: no post-quantum announcement found. Its 2026 HTTPS change was removing SHA-1 (fully disabled Sep 15, 2026). [OFFICIAL] https://github.blog/changelog/2026-04-20-sunsetting-sha-1-in-https-on-github/ ; a roadmap tracker lists GitHub HTTPS as "not yet announced" [3RD] https://pqcconsultancy.com/vendor-pqc-timeline.html
- Slack: no post-quantum roadmap or statement found. Slack's security page: TLS 1.2 or higher, AES-256, SHA-2 signatures in transit; FIPS 140-2 at rest; optional Enterprise Key Management. [OFFICIAL] https://slack.com/resources/why-use-slack/security-at-Slack . Independent scorecards list Slack as "No announcements" (Q1 2026) and classical on api/app/slack.com/wss-primary with "no PQ group on request" (Q3 2026, published Nov 5, 2026). [3RD] https://pqprobe.com/static/pqprobe-vendor-assessment-2026-q3.pdf
- Salesforce (Slack's parent): published a "Salesforce Post-Quantum Cryptography" document dated 2026-03-18 that addresses harvest-now-decrypt-later. The file is behind a login; I did not read it, and I do not know whether it covers Slack. [OFFICIAL: listing only] https://compliance.salesforce.com/en/documents/a00Kd00000z7HMjIAM
- Microsoft: Quantum Safe Program goal "to transition products and services to PQC by 2029" (June 30, 2026). [OFFICIAL] https://www.microsoft.com/en-us/security/blog/2026/06/30/microsoft-advances-quantum-safe-security-as-the-risk-timeline-shifts/ . Teams documents "TLS 1.2 or later with AES-256". [OFFICIAL] https://learn.microsoft.com/en-us/microsoftteams/teams-encryption
- GitLab: GitLab.com HTTPS uses the hybrid [LIVE]. GitLab's support docs describe ML-KEM SSH on current versions (self-managed needs OpenSSH 9.9+ or GitLab 18.2.4+ with gitlab-sshd). [OFFICIAL] https://support.gitlab.com/hc/en-us/articles/23586531345820
- Discord: hybrid on discord.com and the gateway [LIVE]. No Discord statement looked up. [UNVERIFIED: any Discord announcement]
- OpenSSH: post-quantum key exchange default since 9.0 (2022); mlkem768x25519-sha256 default since 10.0 (April 2025); 10.1 warns when a connection is not post-quantum. [OFFICIAL] https://www.openssh.com/pq.html

## 6. Background facts used in the pack

- NIST standardized ML-KEM (FIPS 203) in August 2024. [OFFICIAL] https://csrc.nist.gov/pubs/fips/203/final
- Hybrid X25519MLKEM768 = classical X25519 + ML-KEM-768 together; an attacker must break both. [OFFICIAL: openssh.com/pq.html explains the same for SSH hybrids]
- Dec 1-2, 2026 news (pages confirmed reachable tonight; contents read in the Dec 2 readiness pass): theory papers on a quantum attack against lattice problems; the CIRG review group and the UK NCSC said current standards are not practically affected and advice is unchanged; NSA advised national security systems to speed up migration. [OFFICIAL] https://cirg.org/statements/1/ , https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research . A joint NSA/CISA statement saying "no immediate and widespread threat" is press-reported only. [3RD] https://cyberscoop.com/nsa-post-quantum-cryptography-advisory/
- Signal added post-quantum protection to its protocol (PQXDH). [OFFICIAL] https://signal.org/blog/pqxdh/
- CISA/NSA publish a list of PQC questions to ask vendors. [OFFICIAL: page exists, title seen] https://www.cisa.gov/resources-tools/resources/post-quantum-questions-ask-your-vendors

## 7. Claims to AVOID (they would not survive a fact check)

- "Slack/GitHub are insecure" or "were hacked". False. Say "classical key exchange today; upgrade not announced".
- "I discovered this" or "first to find". Others listed it before us.
- "Salesforce / Microsoft 365 is classical" as a blanket claim. Scorecards disagree by host and date; say "Teams hosts I tested".
- "Quantum-safe" as a claim about any service or about the pack's effect. Use "post-quantum key exchange".
- "Post-quantum is too slow to use" or "it has no cost at all". Chrome measured a 4% median handshake-time increase on desktop; that is small, not zero, and not a reason to skip it.
- "Slack has zero post-quantum anywhere." False: files.slack.com uses it, and as of Dec 12, 2026 wss-primary always did and the main hosts sometimes did.
- "Switching to an Ed25519 key protects GitHub traffic from quantum attack." Wrong cause. The protection comes from SSH's key exchange (mlkem768x25519 / sntrup761x25519). Ed25519 is the login key and is classical; that is fine for now because a recorded login cannot be replayed or decrypted for secrets later. Classical keys still need replacing before a quantum computer exists, once post-quantum SSH keys are available.
- "SSH protects everything on GitHub." No. Only git push/pull/clone over SSH. The website, API, gh CLI, Actions, Codespaces and package downloads still use HTTPS.
- "Your data at rest in Slack/GitHub is at risk." This finding is only about data in transit.
- "Quantum computers will break this by year X." No one knows. Quote ranges with sources, never a date.
- "AI assistants or chat connectors make it worse." A connector talks to the same Slack servers anyone does; it gets the same classical key exchange. It is not a special weakness.
- Any claim about GitHub Enterprise Cloud U.S. region SSH being post-quantum: GitHub says it is excluded.
