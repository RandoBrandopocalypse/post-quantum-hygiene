#!/usr/bin/env bash
# pq-check.sh: does each host use post-quantum (hybrid ML-KEM) key exchange?
# Usage: ./pq-check.sh slack.com github.com [more hosts]   (TRIES=5 ./pq-check.sh ... to repeat)
# Needs OpenSSL 3.5+. Sends no payload, no login (the handshake still names the host you test). Read-only.
set -u
# macOS has no `timeout` by default; run without it there
if command -v timeout >/dev/null 2>&1; then TO="timeout 10"; else TO=""; fi
TRIES="${TRIES:-3}"
case "$TRIES" in
  ''|*[!0-9]*|0) echo "STOP: TRIES must be a positive whole number, got: $TRIES"; exit 1 ;;
esac
if ! openssl list -tls-groups 2>/dev/null | grep -qi X25519MLKEM768; then
  echo "STOP: this OpenSSL ($(openssl version)) cannot offer X25519MLKEM768. Upgrade to 3.5+ first."; exit 2
fi
[ $# -gt 0 ] || { echo "usage: ${0} host [host...]"; exit 1; }
printf "%-34s %-22s %-10s %s\n" HOST DEFAULT PQ_ONLY VERDICT
for h in "$@"; do
  d=0; p=0; last="?"
  for _ in $(seq "$TRIES"); do
    out=$(echo | $TO openssl s_client -connect "$h:443" -servername "$h" 2>/dev/null)
    g=$(printf "%s" "$out" | grep -oE "Negotiated TLS1.3 group: [^ ]+|Peer Temp Key: [^,]+" | head -1 | sed -E 's/.*: //')
    # "<NULL>" or nothing = no real handshake (host down, blocked, or a proxy answered)
    if [ -n "$g" ] && [ "$g" != "<NULL>" ]; then last="$g"; fi
    [ "$g" = "X25519MLKEM768" ] && d=$((d+1))
    echo | $TO openssl s_client -connect "$h:443" -servername "$h" -groups X25519MLKEM768 2>/dev/null \
      | grep -q "Negotiated TLS1.3 group: X25519MLKEM768" && p=$((p+1))
  done
  if [ "$last" = "?" ]; then v="NO ANSWER"
  elif [ "$d" -eq "$TRIES" ]; then v="POST-QUANTUM KX"
  elif [ "$d" -eq 0 ] && [ "$p" -eq 0 ]; then v="CLASSICAL ONLY"
  else v="MIXED"; fi
  printf "%-34s %-22s %-10s %s\n" "$h" "$d/$TRIES($last)" "$p/$TRIES" "$v"
done
