# Sources

Checked Dec 2-3, 2026. Labels: [LIVE] our own test (raw output in evidence/), [OFFICIAL] the company or standards body, [3RD] independent scanner or report.

## Live tests [LIVE]

- TLS key exchange for Slack, GitHub, GitLab, Discord, Microsoft Teams, Vercel, Google, Cloudflare hosts: evidence/node-probe.txt, evidence/openssl-probe.txt, evidence/tally.txt (10 tries per host for the main Slack and GitHub hosts). Run again with tests/run-tests.sh or skills/quantum-safe-check/scripts/pq-check.sh.
- X, Notion, Linear (api.x.com, x.com, api.notion.com, www.notion.so, api.linear.app, linear.app), 11:23 PM CT Dec 2: evidence/node-probe-xnl.txt, evidence/openssl-probe-xnl.txt.
- GitHub SSH was not confirmed from the probe network: outbound SSH on ports 22 and 443 did not reach GitHub (evidence/ssh-probe.txt, address redacted). A try of the ssh-audit.com web scanner (POST https://www.ssh-audit.com/api/server_audit, github.com:22) timed out with no result. The claim rests on GitHub's official changelog plus the Oct 15, 2026 observation linked below.

## GitHub [OFFICIAL]

- SSH adds mlkem768x25519-sha256 (Oct 14, 2026), U.S. data-residency region excluded: https://github.blog/changelog/2026-09-22-security-improvements-for-ssh/
- SSH adds sntrup761x25519-sha512 (Sep 17, 2025); "doesn't impact HTTPS access at all": https://github.blog/engineering/platform-security/post-quantum-security-for-ssh-access-on-github/
- HTTPS SHA-1 removal (2026), no post-quantum HTTPS announcement: https://github.blog/changelog/2026-04-20-sunsetting-sha-1-in-https-on-github/
- SSH over port 443 (ssh.github.com): https://docs.github.com/en/authentication/troubleshooting-ssh/using-ssh-over-the-https-port
- SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent
- Commit signing: https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification
- Push protection: https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection
- Personal access tokens: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens

## Slack / Salesforce

- [OFFICIAL] Slack security page (TLS 1.2+, AES-256 in transit; FIPS 140-2 at rest): https://slack.com/resources/why-use-slack/security-at-Slack
- [OFFICIAL] Message and file retention: https://slack.com/help/articles/203457187-Customize-message-and-file-retention-policies
- [OFFICIAL, listing only; document is login-gated and was not read] Salesforce Post-Quantum Cryptography, 2026-03-18: https://compliance.salesforce.com/en/documents/a00Kd00000z7HMjIAM
- [3RD] PQC Vendor Scorecard Q3 2026 (Slack, Salesforce, Microsoft 365 classical; Zoom meetings hybrid): https://pqprobe.com/static/pqprobe-vendor-assessment-2026-q3.pdf
- [3RD] Weekly tracker, slack.com classical: https://ather-quantum.com/site/slack.com
- [3RD] Same tracker, adoption: 60.7% of the top-10,000 sites it could measure (4,465 of 7,359), 2026-W49, re-read live Dec 2, 11:23 PM CT: https://ather-quantum.com/adoption

## Peers

- [OFFICIAL] Microsoft goal: products and services to PQC by 2029: https://www.microsoft.com/en-us/security/blog/2026/06/30/microsoft-advances-quantum-safe-security-as-the-risk-timeline-shifts/
- [OFFICIAL] Teams encryption (TLS 1.2+ with AES-256): https://learn.microsoft.com/en-us/microsoftteams/teams-encryption
- [OFFICIAL] GitLab post-quantum SSH notes: https://support.gitlab.com/hc/en-us/articles/23586531345820-Troubleshooting-Post-Quantum-SSH-Key-Exchange-Warning-When-Connecting-to-GitLab
- [3RD] GitHub HTTPS classical since Oct 18, 2026: https://caliperpress.com/pqc-tls/objects/github.com/
- [3RD] GitHub SSH observed selecting mlkem768x25519-sha256 (Oct 15, 2026; credential-free, host authentication not completed): https://www.postquantumfield.com/blog/pqc-vendor-support-matrix/
- [3RD] Vendor timeline (GitHub HTTPS "not yet announced"): https://pqcconsultancy.com/vendor-pqc-timeline.html

## Prior work (others listed these hosts as classical before us)

- [3RD] https://caliperpress.com/pqc-tls/objects/github.com/
- [3RD] https://ather-quantum.com/site/slack.com
- [3RD] https://pqprobe.com/static/pqprobe-vendor-assessment-2026-q3.pdf
- [3RD] https://www.appseclab.io/blog/004-is-your-https-post-quantum/

## Speed (is post-quantum key exchange slower?)

- [OFFICIAL] Chrome (Chromium Blog, May 23, 2024): 4% median TLS handshake-time increase on desktop; not noticeable in Core Web Vitals on desktop; more noticeable on Android. Measured on the Kyber-draft hybrid, same size class as today's X25519MLKEM768. https://blog.chromium.org/2024/05/advancing-our-amazing-bet-on-asymmetric.html
- [OFFICIAL] Cloudflare (Oct 28, 2025) cites the same 4% figure and about 1.2 kB client-to-server plus 1.1 kB server-to-client: https://blog.cloudflare.com/pq-2025/

## Background

- [OFFICIAL] OpenSSH post-quantum page (defaults, 10.1 warning, "store now, decrypt later", 5-20 year estimates): https://www.openssh.com/pq.html
- [OFFICIAL] NIST FIPS 203 (ML-KEM): https://csrc.nist.gov/pubs/fips/203/final
- [OFFICIAL] Signal PQXDH: https://signal.org/blog/pqxdh/
- [OFFICIAL] CISA/NSA questions to ask vendors: https://www.cisa.gov/resources-tools/resources/post-quantum-questions-ask-your-vendors
- [OFFICIAL] CIRG statement (Dec 2026): https://cirg.org/statements/1/
- [OFFICIAL] UK NCSC statement (Dec 1, 2026): https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research
- [OFFICIAL] Cloudflare test page for your browser: https://pq.cloudflareresearch.com/
- [OFFICIAL] Slack Enterprise Key Management help page (keys for stored messages/files; Enterprise Grid and Enterprise+ add-on): https://slack.com/help/articles/360019110974-Slack-Enterprise-Key-Management
