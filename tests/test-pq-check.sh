#!/usr/bin/env bash
# Offline tests for pq-check.sh. A stub `openssl` on PATH returns canned handshakes, so no network is used.
# (tests/run-tests.sh is the live suite; this one is deterministic and runs in CI.)
set -u
SCRIPT="$(cd "$(dirname "${0}")/.." && pwd)/skills/quantum-safe-check/scripts/pq-check.sh"
STUB_DIR=$(mktemp -d); trap 'rm -rf "$STUB_DIR"' EXIT
cat > "$STUB_DIR/openssl" <<'STUB'
#!/usr/bin/env bash
case "${1}" in
  version) echo "OpenSSL 3.5.0 (stub)"; exit 0 ;;
  list) [ "${STUB_MODE:-}" = old ] && echo "X25519:secp256r1" || echo "X25519MLKEM768:X25519"; exit 0 ;;
  s_client)
    pq_only=0; case "$*" in *"-groups X25519MLKEM768"*) pq_only=1 ;; esac
    case "${STUB_MODE:-}" in
      hybrid) echo "Negotiated TLS1.3 group: X25519MLKEM768" ;;
      classical) [ "$pq_only" = 1 ] && echo "handshake failure" || echo "Peer Temp Key: X25519, 253 bits" ;;
      mixed) [ "$pq_only" = 1 ] && echo "Negotiated TLS1.3 group: X25519MLKEM768" || echo "Peer Temp Key: X25519, 253 bits" ;;
      noanswer) : ;;
    esac
    exit 0 ;;
esac
STUB
chmod +x "$STUB_DIR/openssl"
pass=0; fail=0
check() { # name, expected-substring, expected-exit, mode, args...
  local name="${1}" want="${2}" rc_want="${3}" mode="${4}"; shift 4
  local out rc
  out=$(PATH="$STUB_DIR:$PATH" STUB_MODE=$mode TRIES=2 bash "$SCRIPT" "$@" 2>&1); rc=$?
  if [ "$rc" = "$rc_want" ] && printf '%s' "$out" | grep -q -- "$want"; then
    echo "PASS $name"; pass=$((pass+1))
  else
    echo "FAIL $name (exit $rc, wanted $rc_want, wanted text: $want)"; printf '    %s\n' "${out//$'\n'/$'\n'    }"; fail=$((fail+1))
  fi
}
check "hybrid host is POST-QUANTUM KX" "POST-QUANTUM KX" 0 hybrid example.test
check "classical host is CLASSICAL ONLY" "CLASSICAL ONLY" 0 classical example.test
check "silent host is NO ANSWER" "NO ANSWER" 0 noanswer example.test
check "old OpenSSL stops with exit 2" "STOP: this OpenSSL" 2 old example.test
check "no host prints usage, exit 1" "usage:" 1 hybrid
check "split result is MIXED" "MIXED" 0 mixed example.test
out=$(PATH="$STUB_DIR:$PATH" STUB_MODE=hybrid TRIES=abc bash "$SCRIPT" example.test 2>&1); rc=$?
if [ "$rc" = 1 ] && printf '%s' "$out" | grep -q "TRIES must be"; then echo "PASS non-numeric TRIES is rejected"; pass=$((pass+1)); else echo "FAIL non-numeric TRIES (exit $rc)"; fail=$((fail+1)); fi
echo "pq-check offline tests: $pass passed, $fail failed"
[ "$fail" = 0 ]
