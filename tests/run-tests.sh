#!/usr/bin/env bash
# shellcheck disable=SC2015,SC2086
# Runs every command from the skill pack on this computer. Uses throwaway keys/repos in a temp dir.
set -u
S="$(cd "$(dirname "${0}")/.." && pwd)/skills"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
pass=0; fail=0; skip=0
ok(){ echo "RESULT: PASS - ${1}"; pass=$((pass+1)); }
no(){ echo "RESULT: FAIL - ${1}"; fail=$((fail+1)); }
sk(){ echo "RESULT: SKIP(env) - ${1}"; skip=$((skip+1)); }
run(){ echo; echo "\$ ${1}"; bash -c "${1}" 2>&1 | head -${2:-12}; }
echo "date: $(date '+%F %H:%M:%S %Z')"
echo "== quantum-safe-check"
run 'openssl version'
run "openssl list -tls-groups 2>/dev/null | tr ':' '\n' | grep -i mlkem"
openssl list -tls-groups | grep -q X25519MLKEM768 && ok "T1 openssl lists X25519MLKEM768" || no T1
run 'node -p process.versions.openssl'; run 'curl --version | head -1'
o=$(echo | openssl s_client -connect slack.com:443 -servername slack.com 2>/dev/null | grep -E "Negotiated TLS1.3 group|Peer Temp Key"); echo "$o"
echo "$o" | grep -qE "Peer Temp Key: X25519|Negotiated TLS1.3 group: X25519MLKEM768" && ok "T2 slack.com default -> X25519 or X25519MLKEM768 (mixed rollout since Dec 12, 2026)" || no "T2 ($o)"
o=$(echo | openssl s_client -connect vercel.com:443 -servername vercel.com 2>/dev/null | grep -E "Negotiated TLS1.3 group|Peer Temp Key"); echo "$o"
echo "$o" | grep -q "X25519MLKEM768" && ok "T3 vercel.com default -> hybrid (positive control)" || no "T3 ($o)"
o=$(echo | openssl s_client -connect github.com:443 -servername github.com -groups X25519MLKEM768 2>&1 | grep -E "Negotiated TLS1.3 group|handshake failure"); echo "$o"
echo "$o" | grep -q "handshake failure" && ok "T4 github.com PQ-only -> handshake failure" || no "T4 ($o)"
o=$(curl -sv -o /dev/null https://github.com 2>&1 | grep "SSL connection using"); echo "$o"
echo "$o" | grep -qi "/ x25519 /" && ok "T5 curl github.com -> x25519" || no "T5 ($o)"
o=$(node -e 'const t=require("tls");const h=process.argv[1];const s=t.connect(443,h,{servername:h},()=>{console.log(h,s.getEphemeralKeyInfo().name);s.end()})' github.com); echo "$o"
[ "$o" = "github.com X25519" ] && ok "T6 node github.com -> X25519" || no "T6 ($o)"
o=$(node -e 'const t=require("tls");const h=process.argv[1];const s=t.connect(443,h,{servername:h},()=>{console.log(h,s.getEphemeralKeyInfo().name);s.end()})' gitlab.com); echo "$o"
[ "$o" = "gitlab.com X25519MLKEM768" ] && ok "T7 node gitlab.com -> hybrid (positive control)" || no "T7 ($o)"
o=$(TRIES=3 $S/quantum-safe-check/scripts/pq-check.sh slack.com github.com files.slack.com vercel.com no-such-host.invalid); echo "$o"
echo "$o" | grep -qE "^slack.com .*(CLASSICAL ONLY|MIXED|POST-QUANTUM KX)" && echo "$o" | grep -q "^github.com .*CLASSICAL ONLY" && echo "$o" | grep -q "^vercel.com .*POST-QUANTUM KX" && echo "$o" | grep -q "^files.slack.com .*POST-QUANTUM KX" && echo "$o" | grep -q "no-such-host.invalid .*NO ANSWER" && ok "T8 pq-check.sh verdicts (github classical, slack answered, post-quantum, no-answer)" || no "T8"
o=$(TRIES=2 $S/quantum-safe-check/scripts/pq-check.sh api.x.com api.notion.com api.linear.app); echo "$o"
[ "$(echo "$o" | grep -c "POST-QUANTUM KX")" = 3 ] && ok "T8b api.x.com, api.notion.com, api.linear.app use post-quantum key exchange" || no "T8b"
run 'ssh -Q kex | grep -E "mlkem768x25519|sntrup761x25519"'
ssh -Q kex | grep -q mlkem768x25519-sha256 && ok "T9 ssh client supports mlkem768x25519-sha256" || no T9
o=$(timeout 20 ssh -v -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -T -l git github.com 2>&1 | grep -E "kex: algorithm|banner line 0|Connection closed" | head -3); echo "$o"
echo "$o" | grep -q "kex: algorithm" && ok "T10 live ssh kex to github" || sk "T10 live SSH to github.com: outbound SSH from this network did not reach GitHub (no kex measured)"
o=$(echo | openssl s_client -connect github.com:443 -servername github.com 2>/dev/null | openssl x509 -noout -issuer); echo "$o"
echo "$o" | grep -q "Sectigo" && ok "T11 issuer check shows public CA (no TLS inspection)" || no "T11 ($o)"
echo; echo "== github-quantum-hygiene (throwaway repo + key in temp dir)"
cd "$T" || exit 1; git init -q repo; cd repo || exit 1; git config user.email test@localhost; git config user.name Test
git remote add origin https://github.com/OWNER/REPO.git; run 'git remote -v'
run 'ssh-keygen -t ed25519 -C "git-signing-key" -f '"$T"'/id_ed25519 -N "" -q && ls '"$T"
[ -f "$T/id_ed25519.pub" ] && grep -q '^ssh-ed25519 ' "$T/id_ed25519.pub" && ok "T12 ssh-keygen ed25519" || no T12
git remote set-url origin "ssh://git@$(printf %s github.com)/OWNER/REPO.git"; run 'git remote -v'
git remote get-url origin | grep -q "^ssh://git@$(printf %s github.com)/OWNER/REPO.git$" && ok "T13 remote switched to SSH" || no T13
git config gpg.format ssh; git config user.signingkey "$T/id_ed25519.pub"; git config commit.gpgsign true
echo hi > a.txt; git add a.txt; git commit -qm signed && ok "T14 signed commit created" || no T14
echo "test@localhost $(cat $T/id_ed25519.pub)" > "$T/allowed"; git config gpg.ssh.allowedSignersFile "$T/allowed"
run 'git log --show-signature -1 | head -3'
git log --show-signature -1 2>&1 | grep -q 'Good "git" signature' && ok "T15 commit signature verifies" || no T15
printf 'TOKEN=ghp_%s\n' FAKEFAKEFAKEFAKEFAKEFAKEFAKEFAKE1234 > leak.txt; git add leak.txt; git -c commit.gpgsign=false commit -qm leak; git rm -q leak.txt; git -c commit.gpgsign=false commit -qm rm
# shellcheck disable=SC2046
o=$(git grep -nE "(ghp_|github_pat_|xox[abpors]-|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|hooks\.slack\.com/services)" $(git rev-list --all) 2>/dev/null | head); echo "$o" | sed -E 's/(ghp_....).*/\1...[masked]/'
echo "$o" | grep -q ghp_ && ok "T16 history secret scan finds a deleted fake token" || no T16
echo; echo "== slack-quantum-hygiene (search terms match sample text)"
printf '%s\n' "here is the password: x" "xoxb-123-fake" "https://hooks.slack.com/services/T0/B0/fake" "AKIA$(printf %s ABCDEFGHIJKLMNOP)" "lunch at noon?" > "$T/sample.txt"
n=$(grep -ciE "password|passwd|token|api key|secret|xoxb-|xoxp-|ghp_|github_pat_|AKIA|BEGIN PRIVATE KEY|hooks.slack.com/services|routing|account number|SSN" "$T/sample.txt"); echo "matched $n of 5 lines (4 sensitive, 1 clean)"
[ "$n" = 4 ] && ok "T17 Slack search terms flag 4/4 sensitive, 0/1 clean" || no "T17 ($n)"
echo; echo "== ssh key exchange against a local test server on loopback (no GitHub contact)"
# Needs an OpenSSH server binary. Set SSHD=/path/to/sshd to override; SSHD_CONF_EXTRA="Option value" adds config lines.
SSHD="${SSHD:-$(command -v sshd 2>/dev/null || true)}"; [ -x "$SSHD" ] || SSHD=/usr/sbin/sshd
if [ -x "$SSHD" ] && [ "$(id -u)" != 0 ]; then
  ssh-keygen -q -t ed25519 -N "" -f "$T/hostkey"; cp "$T/id_ed25519.pub" "$T/authorized_keys"
  PORT=$((22000 + RANDOM % 2000)); ME=$(id -un)
  conf(){ printf '%s\n' "Port $PORT" "ListenAddress 127.0.0.1" "HostKey $T/hostkey" "PidFile $T/sshd.pid" "AuthorizedKeysFile $T/authorized_keys" "UsePAM no" "StrictModes no" ${SSHD_CONF_EXTRA:+"$SSHD_CONF_EXTRA"} "$@" > "$T/sshd_config"; }
  stopd(){ [ -f "$T/sshd.pid" ] && kill "$(cat "$T/sshd.pid")" 2>/dev/null; rm -f "$T/sshd.pid"; sleep 1; }
  cli(){ ssh -i "$T/id_ed25519" -o IdentitiesOnly=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -p "$PORT" "$@" -v -l "$ME" 127.0.0.1 true 2>&1; }
  conf; "$SSHD" -f "$T/sshd_config" -E "$T/sshd.log"; sleep 1
  o=$(cli | grep "kex: algorithm"); echo "default client: $o"
  echo "$o" | grep -qE "mlkem768x25519-sha256|sntrup761x25519-sha512" && ok "T18 default ssh client negotiates a post-quantum hybrid with a modern server" || no "T18 ($o)"
  o=$(cli -o KexAlgorithms=mlkem768x25519-sha256,sntrup761x25519-sha512 | grep "kex: algorithm"); echo "pinned client: $o"
  echo "$o" | grep -qE "mlkem768x25519-sha256|sntrup761x25519-sha512" && ok "T19 KexAlgorithms pin from the github skill works" || no "T19 ($o)"
  stopd; conf "KexAlgorithms curve25519-sha256"; "$SSHD" -f "$T/sshd_config" -E "$T/sshd.log"; sleep 1
  o=$(cli | grep "kex: algorithm"); echo "classical-only server, default client: $o"
  o2=$(cli -o KexAlgorithms=mlkem768x25519-sha256,sntrup761x25519-sha512 | grep -E "no matching key exchange"); echo "classical-only server, pinned client: ${o2:0:90}"
  echo "$o" | grep -q curve25519-sha256 && [ -n "$o2" ] && ok "T20 classical-only server: default shows curve25519-sha256, pinned client fails closed" || no "T20"
  stopd
else
  sk "T18-T20 local ssh server tests: no usable sshd found (install openssh-server, or set SSHD=/absolute/path/to/sshd)"
fi
echo; echo "SUMMARY: pass=$pass fail=$fail skip=$skip"
