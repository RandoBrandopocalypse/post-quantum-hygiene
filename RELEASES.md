# Releases

Dates are America/Chicago. v1.1 is the first tagged release; v1.0 has no tag and links to its commit.

| Version | Date | What changed | Checks | Link |
|---|---|---|---|---|
| v1.0 | 2026-12-03 | Initial public release of the quantum hygiene pack (five skills, bot template, fact sheet, tests). | tests pass=20 fail=0 skip=1; reviewed before release | https://github.com/RandoBrandopocalypse/post-quantum-hygiene/tree/851ba5fa004da1e45574e30d94e8e70a90adc020 |
| v1.1 | 2026-12-05 (published; the first tagged release) | Added a short Why now section to README.md and official-source entries to SOURCES.md; the Executive Order 14412 wording was corrected before release. Skills, tests, and the bot template are unchanged. | tests pass=20 fail=0 skip=1 (T10 live GitHub SSH UNMEASURED); reviewed before release | https://github.com/RandoBrandopocalypse/post-quantum-hygiene/releases/tag/v1.1 |
| v1.2 | 2026-12-18 (published; prepared 2026-12-12) | Slack is now mixed, not classical only: main Slack hosts picked the post-quantum hybrid in 2 to 4 of 10 tries, wss-primary.slack.com 10 of 10. Updated README, FACTS (new section 0), router and Slack skills, and tests T2/T8; added evidence/slack-recheck-2026-12-12.txt. Before publishing, fixed two review findings: Slack skill Rule 5 now gives wss-primary.slack.com 10 of 10 (Dec 12), and T8 fails if slack.com is CLASSICAL ONLY. | tests pass=18 fail=0 skip=1 (T18-T20 local sshd: environment skip, UNMEASURED; T10 live GitHub SSH passed this run); lint 0 problems; gitleaks 0; scrub-check hits are reviewed false positives only (public GitHub handle in repo URLs, git@github.com URL syntax); Gemini advisory review done Dec 18, two findings fixed | https://github.com/RandoBrandopocalypse/post-quantum-hygiene/releases/tag/v1.2 |
