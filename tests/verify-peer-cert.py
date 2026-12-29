#!/usr/bin/env python3
"""Verify a TLS peer certificate against current public CA roots.

Trust anchors come from --cafile, else a Mozilla public-root directory or
bundle shipped by the OS. Extra CAs installed in the system trust store or
in a local CA directory are not loaded. Distrusted p11-kit objects are
skipped. Pass/fail does not depend on the issuer's name.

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
from pathlib import Path

DEFAULT_MOZILLA_DIR = Path("/usr/share/ca-certificates/mozilla")
DEFAULT_PUBLIC_ROOT_FILES = (
    Path("/usr/share/pki/ca-trust-source/ca-bundle.trust.p11-kit"),
    Path("/usr/share/ca-certificates/trust-source/mozilla.trust.p11-kit"),
    Path("/usr/share/pki/trust/ca-certificates-mozilla.trust.p11-kit"),
    Path("/etc/ssl/cert.pem"),
)
SYSTEM_CA_BUNDLES = (
    Path("/etc/ssl/certs/ca-certificates.crt"),
    Path("/etc/pki/tls/certs/ca-bundle.crt"),
    Path("/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem"),
    Path("/etc/ca-certificates/extracted/tls-ca-bundle.pem"),
    Path("/etc/ssl/ca-bundle.pem"),
)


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


def p11_kit_attr(line):
    """Return (name, value) for a p11-kit attribute line, else None."""
    stripped = line.strip()
    if not stripped or stripped.startswith("#") or stripped.startswith("-----"):
        return None
    if ":" in stripped:
        name, value = stripped.split(":", 1)
    elif "=" in stripped:
        name, value = stripped.split("=", 1)
    else:
        return None
    return name.strip().lower(), value.strip().lower()


def p11_kit_object_distrusted(attrs):
    """True when a p11-kit object is not a current TLS trust anchor."""
    if attrs.get("x-distrusted") == "true":
        return True
    if attrs.get("trusted") == "false":
        return True
    return False


def split_p11_kit_pems(text):
    """Return PEM certificates from a p11-kit file, skipping distrusted objects."""
    if "[p11-kit-object-v1]" not in text:
        return split_pems(text)
    blocks = []
    for obj in text.split("[p11-kit-object-v1]")[1:]:
        attrs = {}
        pems = []
        current = []
        in_pem = False
        for line in obj.splitlines():
            stripped = line.strip()
            if stripped.startswith("-----BEGIN "):
                in_pem = True
                current = [line]
                continue
            if in_pem:
                current.append(line)
                if stripped.startswith("-----END "):
                    pems.append("\n".join(current) + "\n")
                    in_pem = False
                continue
            parsed = p11_kit_attr(line)
            if parsed:
                attrs[parsed[0]] = parsed[1]
        if p11_kit_object_distrusted(attrs):
            continue
        for pem in pems:
            if "-----BEGIN CERTIFICATE-----" in pem:
                blocks.append(pem)
    return blocks


def cert_expired(pem):
    """Return True when openssl reports the certificate as expired."""
    proc = subprocess.run(
        ["openssl", "x509", "-noout", "-checkend", "0"],
        input=pem, capture_output=True, text=True,
    )
    return proc.returncode != 0


def mozilla_dir():
    override = os.environ.get("PQH_MOZILLA_CA_DIR")
    return Path(override) if override else DEFAULT_MOZILLA_DIR


def public_root_files():
    override = os.environ.get("PQH_MOZILLA_CA_FILE")
    if override:
        return (Path(override),)
    if os.environ.get("PQH_MOZILLA_CA_DIR"):
        return ()
    return DEFAULT_PUBLIC_ROOT_FILES


def is_system_ca_bundle(path):
    """True when path is a system trust bundle that can include local CAs."""
    try:
        resolved = path.resolve()
    except OSError:
        return False
    for bundle in SYSTEM_CA_BUNDLES:
        try:
            if bundle.exists() and resolved == bundle.resolve():
                return True
        except OSError:
            continue
    return False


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


def load_mozilla_file(path):
    """Load current certificates from a Mozilla PEM or p11-kit bundle."""
    pems = []
    expired = []
    text = path.read_text(encoding="utf-8")
    for pem in split_p11_kit_pems(text):
        if cert_expired(pem):
            expired.append(path.name)
            continue
        pems.append(pem)
    return pems, expired


def assemble_public_roots(dest):
    """Write current public roots to dest. Never reads the system or local CA dirs."""
    searched = []
    directory = mozilla_dir()
    searched.append(str(directory))
    if directory.is_dir() and any(directory.glob("*.crt")):
        pems, expired = load_mozilla_dir(directory)
        source = f"mozilla-dir:{directory}"
        if pems:
            dest.write_text("".join(pems), encoding="utf-8")
            return source, len(pems), expired
    for path in public_root_files():
        searched.append(str(path))
        if not path.is_file() or is_system_ca_bundle(path):
            continue
        pems, expired = load_mozilla_file(path)
        source = f"mozilla-file:{path}"
        if pems:
            dest.write_text("".join(pems), encoding="utf-8")
            return source, len(pems), expired
    raise RuntimeError(
        "Mozilla public CA roots are missing or empty: " + ", ".join(searched)
    )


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
