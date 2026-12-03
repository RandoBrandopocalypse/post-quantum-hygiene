---
name: github-quantum-hygiene
description: >-
  Move git traffic to GitHub's post-quantum SSH path and keep secrets out of
  repos. Use when someone pushes or pulls code on GitHub over https://, stores
  tokens, signs commits, or asks whether GitHub uses post-quantum encryption.
---
# GitHub quantum hygiene

JOB: GitHub's website, API and https:// git still use classical key exchange (as of Dec 2026); post-quantum HTTPS is not announced yet. Credit to GitHub: its SSH already offers post-quantum hybrid key exchange (mlkem768x25519-sha256). Move git to SSH, keep secrets out of repos, and make tokens short-lived.

KNOW THIS FIRST

- The post-quantum part is SSH's key exchange, not your key type. Ed25519 is a classical login key. That is fine for now: a recorded login gives an attacker no secrets to decrypt later. Swap to post-quantum keys when GitHub and OpenSSH offer them.
- SSH covers git clone/pull/push only. The website, API, `gh` CLI, Actions, and package downloads still use HTTPS.
- A public repo has nothing secret in transit. This matters most for private repos and for tokens.
- GitHub Enterprise Cloud with U.S. data residency is excluded from the SSH upgrade (GitHub's own note).

STEPS

1. Check your SSH client can do it:

   ```bash
   ssh -V
   ssh -Q kex | grep -E "mlkem768x25519|sntrup761x25519"
   ```

   Nothing printed = upgrade OpenSSH (9.9+ for ML-KEM, 9.0+ for sntrup761).
   Which one you get by default: OpenSSH 9.0 to 9.8 defaults to `sntrup761x25519-sha512`; 9.9 can do `mlkem768x25519-sha256` but only 10.0 and newer make it the default (openssh.com/pq.html). GitHub offers both on github.com, so an OpenSSH 9.0+ client should already get a post-quantum hybrid there. Step 5 proves it; step 5b makes it a requirement.
2. See how each repo talks to GitHub:

   ```bash
   git remote -v
   ```

   `https://github.com/...` = classical. an SSH remote on github.com (user `git`) = SSH.
3. Make a key (if you have none), with a passphrase:

   ```bash
   ssh-keygen -t ed25519 -C "git-signing-key"
   ```

   Add the `.pub` file to GitHub: Settings > SSH and GPG keys > New SSH key. Share only the `.pub` file; never share or upload the private key (the file without `.pub`).
4. Switch the remote:

   ```bash
   git remote set-url origin ssh://git@$(printf %s github.com)/OWNER/REPO.git
   git remote -v
   ```

5. Prove it is post-quantum:

   ```bash
   ssh -v -T -l git github.com 2>&1 | grep -E "kex: algorithm|successfully authenticated"
   ```

   Want `kex: algorithm: mlkem768x25519-sha256` (or `sntrup761x25519-sha512`). GitHub announced this for github.com SSH on Oct 14, 2026 (changelog Sep 22, 2026). If port 22 is blocked, GitHub also takes SSH on `ssh.github.com` port 443 (`ssh -v -T -p 443 -l git ssh.github.com`). Check that host's `kex: algorithm` line too; we have not separately confirmed that host.
5b. Optional: make post-quantum a requirement, so SSH refuses to connect instead of quietly falling back to a classical method. Add to `~/.ssh/config`:

   ```sshconfig
   Host github.com ssh.github.com
     KexAlgorithms mlkem768x25519-sha256,sntrup761x25519-sha512
   ```

   List only names that `ssh -Q kex` printed in step 1 (on OpenSSH 9.0 to 9.8 use just `sntrup761x25519-sha512`; an unknown name is a config error). We tested this exact setting against local OpenSSH 10.0 test servers: it negotiated `mlkem768x25519-sha256`, and against a classical-only test server it refused with "no matching key exchange method found". Remove it for GitHub Enterprise Cloud with U.S. data residency, which is excluded from the SSH upgrade, or git over SSH will stop working there.
6. Keep secrets out of repos:
   - Add `.env`, `*.pem`, `*.key`, `id_*` to `.gitignore`.
   - Scan before pushing:

     ```bash
     git grep -nE "(ghp_|github_pat_|xox[abpors]-|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|hooks\.slack\.com/services)" $(git rev-list --all) 2>/dev/null | head
     ```

     Any hit = rotate that secret now, then remove it from history (a tool like git-filter-repo), since old commits keep it.
   - Turn on GitHub secret scanning and push protection (repo Settings > Code security).
7. Tokens:
   - Prefer fine-grained personal access tokens with an expiry date and only the repos they need. Delete classic tokens you no longer use (Settings > Developer settings).
   - Rotate any token that was ever pasted into chat, email, or a repo.
   - In automation, use short-lived tokens (GitHub Actions' built-in token, or an app token) instead of long-lived personal ones.
8. Sign commits (proves the commit is yours; not a quantum fix):

   ```bash
   git config --global gpg.format ssh
   git config --global user.signingkey ~/.ssh/id_ed25519.pub
   git config --global commit.gpgsign true
   ```

   Add the same `.pub` on GitHub as a "Signing key". Commits then show "Verified".
9. SSO / company sign-in: signing in to GitHub through your company's identity provider happens over HTTPS (classical today). Session cookies and tokens expire, so they have little "decrypt later" value. Keep sessions short and use SSH for git. Ask your admin before changing org settings.

STOP

- Never print, paste, or commit a private key or token. Never upload the private key anywhere.
- Never push, change a remote on someone else's repo, or change org settings without the owner's yes.
- Do not say GitHub is "hacked" or "unsafe". Say "HTTPS uses classical key exchange today, upgrade not announced yet; SSH already uses post-quantum key exchange".
