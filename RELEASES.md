# Releases

Dates are America/Chicago. v1.1 is the first tagged release; v1.0 has no tag and links to its commit.

| Version | Date | What changed | Checks | Link |
|---|---|---|---|---|
| v1.0 | 2026-12-03 | Initial public release of the quantum hygiene pack (five skills, bot template, fact sheet, tests). | tests pass=20 fail=0 skip=1; reviewed before release | https://github.com/RandoBrandopocalypse/post-quantum-hygiene/tree/851ba5fa004da1e45574e30d94e8e70a90adc020 |
| v1.1 | 2026-12-05 (published; the first tagged release) | Added a short Why now section to README.md and official-source entries to SOURCES.md; the Executive Order 14412 wording was corrected before release. Skills, tests, and the bot template are unchanged. | tests pass=20 fail=0 skip=1 (T10 live GitHub SSH UNMEASURED); reviewed before release | https://github.com/RandoBrandopocalypse/post-quantum-hygiene/releases/tag/v1.1 |
| v1.2 | 2026-12-12 (prepared, not published) | Slack is now mixed, not classical only: main Slack hosts picked the post-quantum hybrid in 2 to 4 of 10 tries, wss-primary.slack.com 10 of 10. Updated README, FACTS (new section 0), router and Slack skills, and tests T2/T8; added evidence/slack-recheck-2026-12-12.txt. | tests pass=17 fail=0 skip=2 (T10 live GitHub SSH and T18-T20 local sshd: environment skips, UNMEASURED); lint 0 problems; gitleaks 0; scrub-check 1 reviewed false positive (git@github.com URL syntax); Gemini advisory review UNMEASURED (bridge not runnable) | Not published. Local branch release/v1.2 only. |
