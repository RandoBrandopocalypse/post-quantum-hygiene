#!/usr/bin/env python3
"""Verify a TLS peer certificate against a public CA bundle.

The default trust anchors are tests/public-ca-bundle.pem only. Extra CAs
installed in the system trust store are not loaded. Pass/fail does not depend
on the issuer's name, so a public CA change does not fail the check.

This still cannot prove the absence of inspection by a CA that is in the
public bundle.
"""
import argparse
import socket
import ssl
import sys
from pathlib import Path

DEFAULT_CAFILE = Path(__file__).resolve().parent / "public-ca-bundle.pem"


def dn_text(name):
    """Format a getpeercert() distinguished name as a single line."""
    if not name:
        return ""
    parts = []
    for rdn in name:
        for key, value in rdn:
            parts.append(f"{key}={value}")
    return ", ".join(parts)


def verify_peer(host, port, cafile, timeout, address=None):
    """Return (ok, lines). ok is True only when the chain and hostname verify."""
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_verify_locations(cafile=str(cafile))
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    connect_host = address or host
    try:
        with socket.create_connection((connect_host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as tls:
                cert = tls.getpeercert()
    except ssl.SSLCertVerificationError as exc:
        return False, [f"VERIFY_FAIL {host}: {exc.verify_message or exc}"]
    except OSError as exc:
        return False, [f"VERIFY_FAIL {host}: {exc}"]
    subject = dn_text(cert.get("subject"))
    issuer = dn_text(cert.get("issuer"))
    return True, [
        f"subject={subject}",
        f"issuer={issuer}",
        f"VERIFY_OK {host} public CA bundle, hostname match",
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("--port", type=int, default=443)
    parser.add_argument("--cafile", type=Path, default=DEFAULT_CAFILE)
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument(
        "--address",
        help="TCP address to connect to; defaults to host. Hostname check still uses host.",
    )
    args = parser.parse_args(argv)
    if not args.cafile.is_file():
        print(f"VERIFY_FAIL {args.host}: CA file not found: {args.cafile}")
        return 1
    ok, lines = verify_peer(
        args.host, args.port, args.cafile, args.timeout, address=args.address
    )
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
