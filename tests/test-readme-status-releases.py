#!/usr/bin/env python3
"""Offline tests for README status release listing."""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
RELEASES = ROOT / "RELEASES.md"

OLD_STATUS = (
    "**Status:** v1.4 (Dec 28, 2026), the latest tagged release. "
    "v1.3 (Dec 19, 2026) came before it. v1.1 (Dec 5, 2026) was the first. "
    "The facts were first tested Dec 2, 2026."
)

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


def release_versions(releases):
    return re.findall(r"^\| (v\d+\.\d+) \|", releases, re.M)


def run_lint(readme_text=None, releases_text=None):
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "repo"
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        if readme_text is not None:
            (dest / "README.md").write_text(readme_text, encoding="utf-8")
        if releases_text is not None:
            (dest / "RELEASES.md").write_text(releases_text, encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "tests/lint.py"],
            cwd=dest, capture_output=True, text=True,
        )
        return proc.returncode, proc.stdout + proc.stderr


def with_status(readme, status):
    lines = []
    replaced = False
    for line in readme.splitlines():
        if line.startswith("**Status:**"):
            lines.append(status)
            replaced = True
        else:
            lines.append(line)
    if not replaced:
        raise RuntimeError("README.md has no **Status:** line")
    return "\n".join(lines) + "\n"


def main():
    readme = README.read_text(encoding="utf-8")
    releases = RELEASES.read_text(encoding="utf-8")
    versions = release_versions(releases)
    latest = versions[-1]

    dropped = "v1.2" if "v1.2" in versions else next(
        version for version in versions if version != latest
    )
    dropped_status = (
        f"**Status:** {latest} (Dec 28, 2026), the latest tagged release. "
        + " ".join(version for version in versions if version != dropped)
        + ". The facts were first tested Dec 2, 2026. "
        "Slack hosts were re-tested Dec 12 and Dec 19, 2026, from one location on those nights; re-test first."
    )
    rc, out = run_lint(readme_text=with_status(readme, dropped_status))
    report(
        rc != 0 and "missing" in out and dropped in out,
        "status that drops an earlier RELEASES.md version is rejected",
        out,
    )

    rc, out = run_lint(readme_text=with_status(readme, OLD_STATUS))
    report(
        rc != 0 and "missing" in out and "v1.2" in out,
        "status that drops v1.2 is rejected",
        out,
    )

    pointed = (
        f"**Status:** {latest} (Dec 28, 2026), the latest tagged release. "
        "Earlier releases are listed in RELEASES.md. "
        "The facts were first tested Dec 2, 2026. "
        "Slack hosts were re-tested Dec 12 and Dec 19, 2026, from one location on those nights; re-test first."
    )
    rc, out = run_lint(readme_text=with_status(readme, pointed))
    report(rc == 0, "status that names the latest release and points to RELEASES.md passes", out)

    listed = (
        "**Status:** " + " ".join(versions) + ". "
        "The facts were first tested Dec 2, 2026. "
        "Slack hosts were re-tested Dec 12 and Dec 19, 2026, from one location on those nights; re-test first."
    )
    rc, out = run_lint(readme_text=with_status(readme, listed))
    report(rc == 0, "status that lists every RELEASES.md version passes", out)

    rc, out = run_lint()
    report(rc == 0, "current README status covers RELEASES.md versions", out)

    future_releases = releases.rstrip() + "\n| v9.9 | 2027-01-15 | Future fixture release. | lint 0 | https://example.invalid/v9.9 |\n"
    stale_pointer = pointed  # still names the previous latest
    rc, out = run_lint(
        readme_text=with_status(readme, stale_pointer),
        releases_text=future_releases,
    )
    report(
        rc != 0 and "v9.9" in out,
        "pointer that still names the previous latest fails after a new release",
        out,
    )

    future_pointer = (
        "**Status:** v9.9 (Jan 15, 2027), the latest tagged release. "
        "Earlier releases are listed in RELEASES.md. "
        "The facts were first tested Dec 2, 2026. "
        "Slack hosts were re-tested Dec 12 and Dec 19, 2026, from one location on those nights; re-test first."
    )
    rc, out = run_lint(
        readme_text=with_status(readme, future_pointer),
        releases_text=future_releases,
    )
    report(
        rc == 0,
        "pointer that names a future latest release and RELEASES.md passes",
        out,
    )

    substring_releases = releases.rstrip() + (
        "\n| v1.10 | 2027-02-01 | Substring fixture release. | lint 0 | "
        "https://example.invalid/v1.10 |\n"
    )
    substring_status = (
        "**Status:** v1.10 (Feb 1, 2027), the latest tagged release. "
        + " ".join(version for version in versions if version != "v1.1")
        + ". The facts were first tested Dec 2, 2026. "
        "Slack hosts were re-tested Dec 12 and Dec 19, 2026, from one location on those nights; re-test first."
    )
    rc, out = run_lint(
        readme_text=with_status(readme, substring_status),
        releases_text=substring_releases,
    )
    report(
        rc != 0 and "missing" in out and "v1.1" in out,
        "status that names v1.10 does not count as naming v1.1",
        out,
    )

    print(f"readme status release tests: {pass_n} passed, {fail_n} failed")
    return 1 if fail_n else 0


if __name__ == "__main__":
    sys.exit(main())
