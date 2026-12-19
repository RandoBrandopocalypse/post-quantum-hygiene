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
- [3RD] Weekly tracker, slack.com classical when read Dec 2, 2026; re-read Dec 19, 2026, it says slack.com negotiates X25519MLKEM768 (last scanned 2026-12-14): https://ather-quantum.com/site/slack.com
- [3RD] Daily tracker, slack.com accepted X25519MLKEM768 on 2026-12-19 (read Dec 19, 2026): https://apitracker.io/post-quantum/slack
- [LIVE] Slack re-check, Dec 19, 2026, 3:02 AM CST: evidence/slack-recheck-2026-12-19.txt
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

## Why now (official and industry sources, accessed December 3, 2026)

Checked from this network on December 3, 2026. Only pages and documents we opened are listed. A Cloudflare short link, https://cfl.re/49fhK3H, redirected to the CISA page of the U.S. government joint statement (final URL below), not to a Cloudflare blog post.

- [OFFICIAL] U.S. government joint statement, released December 2, 2026, from the Office of the National Cyber Director, NSA, and CISA. Current assessment: recent advances "do not present an immediate and widespread threat" to cryptography now in use; government and industry should "expeditiously upgrade" digital infrastructure; Executive Order 14412 already aimed to accelerate a post-quantum cryptography readiness posture, and the administration has further accelerated that effort. https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities (same document as https://cfl.re/49fhK3H)
- [OFFICIAL] NSA press release, December 2, 2026: advises National Security Systems owners, operators, and vendors to immediately accelerate the transition to post-quantum cryptography; points to an advisory, "Immediate Actions to Push Toward Post-Quantum"; lists immediate steps including inventory, CNSA 2.0 in acquisitions, and "Verify vendor PQC readiness and implement mitigations now." https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/
- [OFFICIAL] NSA Post-Quantum Cryptography Resource Hub: under Executive Order 14412 and the Commercial National Security Algorithm suite, NSA requires that all new commercial National Security Systems support quantum-resistant algorithms by 2027, with legacy systems to be phased out by 2030. These dates apply to National Security Systems, not to general public websites. The hub also lists the December 2, 2026 advisory. https://www.nsa.gov/Cybersecurity/Post-Quantum-Cryptography-Resource-Hub/
- [OFFICIAL] Industry joint statement, dated December 2, 2026, published by Anthropic on behalf of a group of major technology companies (published signer lists differ between versions, so this pack does not restate them): they "strongly support the guidance issued by the U.S. government urging organizations to move to the algorithms in the National Institute of Standards and Technology (NIST) Post-Quantum Cryptography (PQC) standards and to accelerate the migration as soon as possible." https://www.anthropic.com/news/joint-statement-post-quantum-cryptography
- [OFFICIAL] Cloudflare blog, December 3, 2026, "Project Quantum Leap: Cloudflare will be fully post-quantum in 2027." Quotes the government joint statement (including "do not present an immediate and widespread threat" and "expeditiously upgrade our digital infrastructure") and says Cloudflare is moving its own full post-quantum target from 2029 to 2027. We did not measure Cloudflare's traffic figures. https://blog.cloudflare.com/project-quantum-leap/
- [OFFICIAL] NIST FIPS 203, Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM), published August 13, 2024 (also listed under Background): https://csrc.nist.gov/pubs/fips/203/final
- [OFFICIAL] NIST FIPS 204, Module-Lattice-Based Digital Signature Standard (ML-DSA), published August 13, 2024. Read the CSRC publication page and the official PDF (https://doi.org/10.6028/NIST.FIPS.204). https://csrc.nist.gov/pubs/fips/204/final
- [OFFICIAL] NIST FIPS 205, Stateless Hash-Based Digital Signature Standard (SLH-DSA), published August 13, 2024. The CSRC HTML page did not load (HTTP 503) at the time we checked; the official PDF was read instead: https://doi.org/10.6028/NIST.FIPS.205 and https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf
- [OFFICIAL] NIST IR 8547, Transition to Post-Quantum Cryptography Standards, final, October 2026 (document history on the CSRC page: final on October 27, 2026). Describes NIST's transition approach and, in the report text, states that NIST will deprecate quantum-vulnerable public-key cryptography after 2030 and disallow its use under NIST standards and guidelines after 2035, while earlier deadlines apply to the most sensitive federal systems under Executive Order 14412 and OMB Memorandum M-26-15. CSRC page: https://csrc.nist.gov/pubs/ir/8547/final Publication: https://doi.org/10.6028/NIST.IR.8547
