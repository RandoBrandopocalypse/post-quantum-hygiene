#!/usr/bin/env python3
"""Verify a TLS peer certificate against current public CA roots.

Trust anchors come from --cafile, else the OS Mozilla certificate directory,
else a fresh Mozilla extract from curl.se. Extra CAs installed in the system
trust store or in the local CA directory are not loaded. Pass/fail does not
depend on the issuer's name.

This still cannot prove the absence of inspection by a CA that is in the
public root set.
"""
import argparse
import os
import socket
import ssl
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

DEFAULT_MOZILLA_DIR = Path("/usr/share/ca-certificates/mozilla")
DEFAULT_PUBLIC_CA_URL = "https://curl.se/ca/cacert.pem"


def dn_text(name):
    """Format a getpeercert() distinguished name as a single line."""
    if not name:
        return ""
    parts = []
    for rdn in name:
        for key, value in rdn:
            parts.append(f"{key}={value}")
    return ", ".join(parts)


def split_pems(text):
    """Return PEM certificate blocks from a bundle or directory file."""
    blocks = []
    current = []
    for line in text.splitlines():
        current.append(line)
        if line.strip() == "-----END CERTIFICATE-----":
            blocks.append("\n".join(current) + "\n")
            current = []
    return blocks


def cert_expired(pem):
    """Return True when openssl reports the certificate as expired."""
    proc = subprocess.run(
        ["openssl", "x509", "-noout", "-checkend", "0"],
        input=pem, capture_output=True, text=True,
    )
    return proc.returncode != 0


def mozilla_dir():
    return Path(os.environ.get("PQH_MOZILLA_CA_DIR", DEFAULT_MOZILLA_DIR))


def public_ca_url():
    return os.environ.get("PQH_PUBLIC_CA_URL", DEFAULT_PUBLIC_CA_URL)


def load_mozilla_dir(directory):
    """Load current certificates from a Mozilla-style directory of .crt files."""
    pems = []
    expired = []
    for path in sorted(directory.glob("*.crt")):
        text = path.read_text(encoding="utf-8")
        for pem in split_pems(text) or [text]:
            if "BEGIN CERTIFICATE" not in pem:
                continue
            if cert_expired(pem):
                expired.append(path.name)
                continue
            pems.append(pem if pem.endswith("\n") else pem + "\n")
    return pems, expired


def fetch_mozilla_extract(url):
    """Download the current curl.se Mozilla extract. Used when the OS dir is absent."""
    with urllib.request.urlopen(url, timeout=15) as response:
        text = response.read().decode("utf-8")
    pems = []
    expired = []
    for pem in split_pems(text):
        if cert_expired(pem):
            expired.append("fetched-cert")
            continue
        pems.append(pem)
    return pems, expired


def assemble_public_roots(dest):
    """Write current public roots to dest. Never reads the system or local CA dirs."""
    directory = mozilla_dir()
    expired = []
    source = ""
    if directory.is_dir() and any(directory.glob("*.crt")):
        pems, expired = load_mozilla_dir(directory)
        source = f"mozilla-dir:{directory}"
    else:
        pems, expired = fetch_mozilla_extract(public_ca_url())
        source = f"mozilla-extract:{public_ca_url()}"
    if not pems:
        raise RuntimeError(f"no current public CA roots from {source}")
    dest.write_text("".join(pems), encoding="utf-8")
    return source, len(pems), expired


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
        f"VERIFY_OK {host} public CA roots, hostname match",
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", nargs="?")
    parser.add_argument("--port", type=int, default=443)
    parser.add_argument("--cafile", type=Path)
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument(
        "--address",
        help="TCP address to connect to; defaults to host. Hostname check still uses host.",
    )
    parser.add_argument(
        "--check-public-roots",
        action="store_true",
        help="Print the public-root source, count, and any expired roots, then exit.",
    )
    args = parser.parse_args(argv)
    if args.check_public_roots:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "public-roots.pem"
            try:
                source, count, expired = assemble_public_roots(dest)
            except (OSError, RuntimeError) as exc:
                print(f"PUBLIC_ROOTS_FAIL {exc}")
                return 1
        print(f"PUBLIC_ROOTS_OK source={source} count={count} expired_skipped={len(expired)}")
        for name in expired:
            print(f"EXPIRED_ROOT {name}")
        return 0
    if not args.host:
        parser.error("host is required unless --check-public-roots is set")
    cafile = args.cafile
    tmp_dir = None
    try:
        if cafile is None:
            tmp_dir = tempfile.TemporaryDirectory()
            cafile = Path(tmp_dir.name) / "public-roots.pem"
            try:
                assemble_public_roots(cafile)
            except (OSError, RuntimeError) as exc:
                print(f"VERIFY_FAIL {args.host}: {exc}")
                return 1
        elif not cafile.is_file():
            print(f"VERIFY_FAIL {args.host}: CA file not found: {cafile}")
            return 1
        ok, lines = verify_peer(
            args.host, args.port, cafile, args.timeout, address=args.address
        )
        print("\n".join(lines))
        return 0 if ok else 1
    finally:
        if tmp_dir is not None:
            tmp_dir.cleanup()


if __name__ == "__main__":
    sys.exit(main())
