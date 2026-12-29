#!/usr/bin/env python3
"""Offline tests for public-CA peer verification (no network).

These checks must fail on the old T11 issuer-name match and pass on the
public-CA verifier. Live T11 still needs the network; this file does not.
"""
import importlib.util
import os
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERIFY = ROOT / "tests" / "verify-peer-cert.py"
RUN_TESTS = ROOT / "tests" / "run-tests.sh"

OLD_T11 = """
o=$(echo | openssl s_client -connect github.com:443 -servername github.com 2>/dev/null | openssl x509 -noout -issuer); echo "$o"
echo "$o" | grep -qE "Sectigo|Let.s Encrypt" && ok "T11 issuer check shows public CA (no TLS inspection; Sectigo or Let's Encrypt)" || no "T11 ($o)"
"""

pass_n = 0
fail_n = 0


def report(ok, name, detail=""):
    global pass_n, fail_n
    if ok:
        print(f"PASS {name}")
        pass_n += 1
    else:
        extra = f" ({detail})" if detail else ""
        print(f"FAIL {name}{extra}")
        fail_n += 1


def t11_problems(text):
    """Return problems if T11 still matches issuer names or overclaims."""
    problems = []
    if "Sectigo" in text or "Let.s Encrypt" in text or "Let's Encrypt" in text:
        problems.append("T11 must not pass or fail by matching certificate issuer names")
    if "no TLS inspection" in text:
        problems.append("T11 must not claim that TLS inspection is absent")
    if "verify-peer-cert.py" not in text:
        problems.append("T11 must call tests/verify-peer-cert.py")
    if "public CA roots" not in text:
        problems.append("T11 label must say it verifies against current public CA roots")
    return problems


def openssl(*args):
    proc = subprocess.run(["openssl", *args], capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "openssl failed")


def make_ca(dirpath, name, cn):
    key = dirpath / f"{name}.key"
    crt = dirpath / f"{name}.crt"
    openssl(
        "req", "-x509", "-newkey", "rsa:2048", "-sha256", "-days", "2", "-nodes",
        "-keyout", str(key), "-out", str(crt), "-subj", f"/CN={cn}",
    )
    return key, crt


def make_leaf(dirpath, name, ca_key, ca_crt, dns, days="2"):
    key = dirpath / f"{name}.key"
    csr = dirpath / f"{name}.csr"
    crt = dirpath / f"{name}.crt"
    ext = dirpath / f"{name}.ext"
    ext.write_text(f"subjectAltName=DNS:{dns}\n", encoding="utf-8")
    openssl(
        "req", "-newkey", "rsa:2048", "-nodes", "-keyout", str(key),
        "-out", str(csr), "-subj", f"/CN={dns}",
    )
    openssl(
        "x509", "-req", "-in", str(csr), "-CA", str(ca_crt), "-CAkey", str(ca_key),
        "-CAcreateserial", "-out", str(crt), "-days", days, "-sha256",
        "-extfile", str(ext),
    )
    return key, crt


def make_expired_leaf(dirpath, name, ca_key, ca_crt, dns):
    """Issue a leaf whose validity window is already over. openssl x509 -days rejects negatives on some builds."""
    key = dirpath / f"{name}.key"
    csr = dirpath / f"{name}.csr"
    crt = dirpath / f"{name}.crt"
    ext = dirpath / f"{name}.ext"
    cnf = dirpath / f"{name}.cnf"
    ext.write_text(f"subjectAltName=DNS:{dns}\n", encoding="utf-8")
    openssl(
        "req", "-newkey", "rsa:2048", "-nodes", "-keyout", str(key),
        "-out", str(csr), "-subj", f"/CN={dns}",
    )
    (dirpath / f"{name}.index").write_text("", encoding="utf-8")
    (dirpath / f"{name}.serial").write_text("01\n", encoding="utf-8")
    cnf.write_text(
        "\n".join(
            [
                "[ ca ]",
                "default_ca = default",
                "[ default ]",
                f"dir = {dirpath}",
                f"database = {dirpath / f'{name}.index'}",
                f"new_certs_dir = {dirpath}",
                f"certificate = {ca_crt}",
                f"private_key = {ca_key}",
                f"serial = {dirpath / f'{name}.serial'}",
                "default_md = sha256",
                "policy = policy",
                "copy_extensions = copy",
                "[ policy ]",
                "commonName = supplied",
                "",
            ]
        ),
        encoding="utf-8",
    )
    openssl(
        "ca", "-batch", "-config", str(cnf), "-in", str(csr), "-out", str(crt),
        "-startdate", "20200101000000Z", "-enddate", "20200102000000Z",
        "-extfile", str(ext),
    )
    return key, crt


class TlsServer:
    def __init__(self, certfile, keyfile):
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(certfile, keyfile)
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(8)
        self.port = self.sock.getsockname()[1]
        self.thread = threading.Thread(target=self._serve, daemon=True)
        self.thread.start()

    def _serve(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            try:
                tls = self.ctx.wrap_socket(conn, server_side=True)
                tls.recv(16)
                tls.close()
            except OSError:
                conn.close()

    def close(self):
        self.sock.close()


def run_verify(host, port, cafile=None, address="127.0.0.1", env=None):
    cmd = [
        sys.executable, str(VERIFY), host,
        "--port", str(port), "--timeout", "3",
        "--address", address,
    ]
    if cafile is not None:
        cmd.extend(["--cafile", str(cafile)])
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    return proc.returncode, proc.stdout + proc.stderr


def run_check_roots(env=None):
    proc = subprocess.run(
        [sys.executable, str(VERIFY), "--check-public-roots"],
        capture_output=True, text=True, env=env,
    )
    return proc.returncode, proc.stdout + proc.stderr


def load_verify_module():
    spec = importlib.util.spec_from_file_location("verify_peer_cert", VERIFY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def p11_kit_object(pem, trusted=None, distrusted=None, after_cert=False):
    """Return one p11-kit object. Trust flags may follow the certificate."""
    lines = ["[p11-kit-object-v1]"]
    flags = []
    if trusted is not None:
        flags.append(f"trusted: {'true' if trusted else 'false'}")
    if distrusted is not None:
        flags.append(f"x-distrusted: {'true' if distrusted else 'false'}")
    body = pem if pem.endswith("\n") else pem + "\n"
    if after_cert:
        return "\n".join(lines) + "\n" + body + "\n".join(flags) + "\n"
    return "\n".join(lines + flags) + "\n" + body


def default_context_accepts(server_hostname, port, cafile, address="127.0.0.1"):
    """Ordinary verification: a CA added to this context is trusted."""
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_verify_locations(cafile=str(cafile))
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    try:
        with socket.create_connection((address, port), timeout=3) as sock:
            with ctx.wrap_socket(sock, server_hostname=server_hostname):
                return True
    except ssl.SSLError:
        return False


def main():
    old_problems = t11_problems(OLD_T11)
    report(bool(old_problems), "old T11 issuer-name match is rejected", "; ".join(old_problems))

    current = RUN_TESTS.read_text(encoding="utf-8")
    current_problems = t11_problems(current)
    report(not current_problems, "current T11 uses the public CA verifier", "; ".join(current_problems))

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        public_key, public_crt = make_ca(tmp_path, "public", "Test Public CA")
        rotated_key, rotated_crt = make_ca(tmp_path, "rotated", "Renamed Public CA")
        intercept_key, intercept_crt = make_ca(tmp_path, "intercept", "Local Intercept CA")
        public_bundle = tmp_path / "public-bundle.pem"
        public_bundle.write_text(
            public_crt.read_text(encoding="utf-8") + rotated_crt.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        system_plus_intercept = tmp_path / "system-plus-intercept.pem"
        system_plus_intercept.write_text(
            public_bundle.read_text(encoding="utf-8") + intercept_crt.read_text(encoding="utf-8"),
            encoding="utf-8",
        )

        leaf_key, leaf_crt = make_leaf(tmp_path, "leaf", public_key, public_crt, "github.com")
        server = TlsServer(leaf_crt, leaf_key)
        try:
            rc, out = run_verify("github.com", server.port, public_bundle)
            report(rc == 0 and "VERIFY_OK" in out, "public CA leaf for github.com verifies", out)
            report(
                default_context_accepts("127.0.0.1", server.port, public_bundle) is False,
                "hostname mismatch fails ordinary verification",
            )
            rc, out = run_verify("wrong.example", server.port, public_bundle)
            report(rc != 0 and "VERIFY_FAIL" in out, "hostname mismatch fails the verifier", out)
        finally:
            server.close()

        rot_key, rot_crt = make_leaf(tmp_path, "rotated-leaf", rotated_key, rotated_crt, "github.com")
        server = TlsServer(rot_crt, rot_key)
        try:
            rc, out = run_verify("github.com", server.port, public_bundle)
            report(
                rc == 0 and "VERIFY_OK" in out,
                "issuer rename still verifies when the new public CA is in the bundle",
                out,
            )
        finally:
            server.close()

        mitm_key, mitm_crt = make_leaf(
            tmp_path, "mitm-leaf", intercept_key, intercept_crt, "github.com"
        )
        server = TlsServer(mitm_crt, mitm_key)
        try:
            ordinary = default_context_accepts("github.com", server.port, system_plus_intercept)
            report(
                ordinary,
                "ordinary verification accepts an interception CA added to the trust store",
            )
            rc, out = run_verify("github.com", server.port, public_bundle)
            report(
                rc != 0 and "VERIFY_FAIL" in out,
                "public CA bundle rejects that same interception certificate",
                out,
            )
        finally:
            server.close()

        exp_key, exp_crt = make_expired_leaf(
            tmp_path, "expired-leaf", public_key, public_crt, "github.com"
        )
        server = TlsServer(exp_crt, exp_key)
        try:
            rc, out = run_verify("github.com", server.port, public_bundle)
            report(rc != 0 and "VERIFY_FAIL" in out, "expired certificate fails the verifier", out)
        finally:
            server.close()

        mozilla_dir = tmp_path / "mozilla"
        local_dir = tmp_path / "local"
        mozilla_dir.mkdir()
        local_dir.mkdir()
        (mozilla_dir / "public.crt").write_text(public_crt.read_text(encoding="utf-8"), encoding="utf-8")
        (local_dir / "intercept.crt").write_text(intercept_crt.read_text(encoding="utf-8"), encoding="utf-8")
        env = os.environ.copy()
        env["PQH_MOZILLA_CA_DIR"] = str(mozilla_dir)
        env["PQH_LOCAL_CA_DIR"] = str(local_dir)
        rc, out = run_check_roots(env)
        report(
            rc == 0 and "PUBLIC_ROOTS_OK" in out and "mozilla-dir:" in out,
            "public roots load from the Mozilla directory",
            out,
        )

        leaf_key, leaf_crt = make_leaf(tmp_path, "mozilla-leaf", public_key, public_crt, "github.com")
        server = TlsServer(leaf_crt, leaf_key)
        try:
            rc, out = run_verify("github.com", server.port, env=env)
            report(rc == 0 and "VERIFY_OK" in out, "Mozilla directory roots verify a public CA leaf", out)
        finally:
            server.close()

        server = TlsServer(mitm_crt, mitm_key)
        try:
            rc, out = run_verify("github.com", server.port, env=env)
            report(
                rc != 0 and "VERIFY_FAIL" in out,
                "local interception CA directory is ignored",
                out,
            )
        finally:
            server.close()

        expired_root_key, expired_root_crt = make_expired_leaf(
            tmp_path, "expired-root", public_key, public_crt, "expired-root.example"
        )
        (mozilla_dir / "expired.crt").write_text(
            expired_root_crt.read_text(encoding="utf-8"), encoding="utf-8"
        )
        rc, out = run_check_roots(env)
        report(
            rc == 0 and "EXPIRED_ROOT expired.crt" in out,
            "expired public root is detected and skipped",
            out,
        )

        empty_dir = tmp_path / "empty-mozilla"
        empty_dir.mkdir()
        missing_env = os.environ.copy()
        missing_env["PQH_MOZILLA_CA_DIR"] = str(empty_dir)
        rc, out = run_check_roots(missing_env)
        report(
            rc != 0 and "PUBLIC_ROOTS_FAIL" in out and "missing or empty" in out,
            "missing Mozilla directory fails closed",
            out,
        )

        bundle = tmp_path / "mozilla.trust.p11-kit"
        bundle.write_text(public_crt.read_text(encoding="utf-8"), encoding="utf-8")
        file_env = os.environ.copy()
        file_env["PQH_MOZILLA_CA_DIR"] = str(empty_dir)
        file_env["PQH_MOZILLA_CA_FILE"] = str(bundle)
        rc, out = run_check_roots(file_env)
        report(
            rc == 0 and "mozilla-file:" in out,
            "Mozilla bundle file is used when the directory is empty",
            out,
        )

        leaf_key, leaf_crt = make_leaf(tmp_path, "file-leaf", public_key, public_crt, "github.com")
        server = TlsServer(leaf_crt, leaf_key)
        try:
            rc, out = run_verify("github.com", server.port, env=file_env)
            report(rc == 0 and "VERIFY_OK" in out, "Mozilla bundle file verifies a public CA leaf", out)
        finally:
            server.close()

        server = TlsServer(mitm_crt, mitm_key)
        try:
            rc, out = run_verify("github.com", server.port, env=file_env)
            report(
                rc != 0 and "VERIFY_FAIL" in out,
                "Mozilla bundle file still rejects an interception certificate",
                out,
            )
        finally:
            server.close()

        server = TlsServer(mitm_crt, mitm_key)
        try:
            rc, out = run_verify("github.com", server.port, env=missing_env)
            report(
                rc != 0 and "VERIFY_FAIL" in out,
                "missing Mozilla directory does not fall back to the system trust store",
                out,
            )
        finally:
            server.close()

        verify = load_verify_module()
        suse_bundle = Path("/usr/share/pki/trust/ca-certificates-mozilla.trust.p11-kit")
        suse_system = Path("/etc/ssl/ca-bundle.pem")
        report(
            suse_bundle in verify.DEFAULT_PUBLIC_ROOT_FILES,
            "SUSE Mozilla bundle path is a public-root source",
        )
        report(
            suse_system in verify.SYSTEM_CA_BUNDLES,
            "SUSE system CA bundle is excluded from public roots",
        )

        p11_bundle = tmp_path / "mixed.trust.p11-kit"
        p11_bundle.write_text(
            p11_kit_object(public_crt.read_text(encoding="utf-8"), trusted=True)
            + p11_kit_object(
                intercept_crt.read_text(encoding="utf-8"),
                trusted=False,
                distrusted=True,
                after_cert=True,
            ),
            encoding="utf-8",
        )
        p11_env = os.environ.copy()
        p11_env["PQH_MOZILLA_CA_DIR"] = str(empty_dir)
        p11_env["PQH_MOZILLA_CA_FILE"] = str(p11_bundle)
        rc, out = run_check_roots(p11_env)
        report(
            rc == 0 and "count=1" in out,
            "p11-kit loader keeps only the trusted root",
            out,
        )

        leaf_key, leaf_crt = make_leaf(tmp_path, "p11-leaf", public_key, public_crt, "github.com")
        server = TlsServer(leaf_crt, leaf_key)
        try:
            rc, out = run_verify("github.com", server.port, env=p11_env)
            report(rc == 0 and "VERIFY_OK" in out, "trusted p11-kit root verifies a public CA leaf", out)
        finally:
            server.close()

        server = TlsServer(mitm_crt, mitm_key)
        try:
            rc, out = run_verify("github.com", server.port, env=p11_env)
            report(
                rc != 0 and "VERIFY_FAIL" in out,
                "distrusted p11-kit root is not a trust anchor",
                out,
            )
        finally:
            server.close()

    print(f"verify-peer-cert offline tests: {pass_n} passed, {fail_n} failed")
    return 1 if fail_n else 0


if __name__ == "__main__":
    sys.exit(main())
