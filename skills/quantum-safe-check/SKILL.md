---
name: quantum-safe-check
description: >-
  Test which of your services use post-quantum key exchange today. Use when
  someone asks "is my connection to X quantum-safe?", wants to
  check Slack, GitHub, or any website, or wants a list of which tools still use
  the old lock.
---
# Quantum-safe check

JOB: Find out, with a real test, whether a service's connection uses the new hybrid lock (X25519MLKEM768 for websites, mlkem768x25519-sha256 or sntrup761x25519-sha512 for SSH). Report it in plain words.

NEEDS: OpenSSL 3.5 or newer (`openssl version`), or Node built on OpenSSL 3.5+ (`node -p process.versions.openssl`), or curl built on OpenSSL 3.5+ (`curl --version`). Older tools cannot ask for the new lock, so every result looks "classical". Many curl builds, including the one built into macOS, are like this. Check the version first, and say the version in every result.

STEPS

1. Check your tools.

   ```bash
   openssl version
   openssl list -tls-groups 2>/dev/null | tr ':' '\n' | grep -i mlkem
   ```

   If `X25519MLKEM768` is not listed, stop and say "this computer's tools are too old to test". Do not report a result.
2. Test one website the normal way (what an up-to-date browser gets):

   ```bash
   echo | openssl s_client -connect slack.com:443 -servername slack.com 2>/dev/null | grep -E "Negotiated TLS1.3 group|Peer Temp Key"
   ```

   `Negotiated TLS1.3 group: X25519MLKEM768` = post-quantum hybrid key exchange.
   `Peer Temp Key: X25519` (or secp256r1/secp384r1/secp521r1) = classical only.
3. Test whether the server can do it at all (offer only the new lock):

   ```bash
   echo | openssl s_client -connect github.com:443 -servername github.com -groups X25519MLKEM768 2>&1 | grep -E "Negotiated TLS1.3 group|handshake failure"
   ```

   `handshake failure` = the server does not support it.
   `Negotiated TLS1.3 group: <NULL>` or no output = no real answer (host down, blocked, or a network box answered). Not a result.
4. Same check with curl, if you prefer:

   ```bash
   curl -sv -o /dev/null https://github.com 2>&1 | grep "SSL connection using"
   ```

   Look at the third field: `X25519MLKEM768` = post-quantum hybrid; `x25519` = classical. Only trust this if `curl --version` shows OpenSSL 3.5 or newer. macOS's built-in curl does not qualify.
5. Same check with Node:

   ```bash
   node -e 'const t=require("tls");const h=process.argv[1];const s=t.connect(443,h,{servername:h},()=>{console.log(h,s.getEphemeralKeyInfo().name);s.end()})' github.com
   ```

6. Many hosts at once: run `scripts/pq-check.sh host1 host2 ...` (prints one line per host).
7. SSH (for git):

   ```bash
   ssh -Q kex | grep -E "mlkem768x25519|sntrup761x25519"
   ssh -v -T -l git github.com 2>&1 | grep "kex: algorithm"
   ```

   The first shows your client can do it. The second shows what was actually used (`mlkem768x25519-sha256` or `sntrup761x25519-sha512` = post-quantum hybrid). OpenSSH 10.1+ also prints a warning when a connection is not post-quantum.
8. In a browser (no tools): Chrome or Edge, open the site, press F12, Security tab. The connection line names the key exchange. `X25519MLKEM768` = post-quantum hybrid.
9. Run each test 3 to 10 times. Big services run many servers; some may differ. Report "x of N tries".

HOW TO SAY IT

- "Post-quantum key exchange: yes / no / mixed (x of N)". Name the host, date, time, tool and tool version.
- Never call a service "quantum-safe". Say "uses post-quantum key exchange".
- "No" means "uses today's strong classical lock". It does NOT mean hacked or readable now.
- This test only checks the key exchange. Certificates are still classical everywhere; that is normal and a later problem.

STOP

- Tools too old: stop, say so, do not guess.
- A company network or VPN that inspects traffic answers for the site. If the certificate issuer is your company, not a public CA, the result is about your company's box, not the service. Check with `openssl s_client ... | openssl x509 -noout -issuer`.
- Never test with a password, token, or logged-in session. These checks need none.
