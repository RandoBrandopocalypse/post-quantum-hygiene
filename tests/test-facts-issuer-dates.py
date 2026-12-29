#!/usr/bin/env python3
"""Offline tests for dated FACTS.md certificate-issuer claims."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT / "FACTS.md"

DATED_CLAIM = (
    "On Dec 2, 2026, the certificates returned belonged to the real public services "
    "(Sectigo for github.com, Let's Encrypt for slack.com), so the TLS handshake "
    "was with the real service."
)
UNDATED_CLAIM = (
    "The certificates returned belonged to the real public services "
    "(Sectigo for github.com, Let's Encrypt for slack.com), so the TLS handshake "
    "was with the real service."
)
HEADING_CLAIM = "github.com certificate came from Let's Encrypt."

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


def run_lint_with_facts(facts_text):
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "repo"
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        (dest / "FACTS.md").write_text(facts_text, encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "tests/lint.py"],
            cwd=dest, capture_output=True, text=True,
        )
        return proc.returncode, proc.stdout + proc.stderr


def main():
    current = FACTS.read_text(encoding="utf-8")
    rc, out = run_lint_with_facts(current)
    report(rc == 0, "current FACTS.md issuer claims are dated", out)

    undated = current.replace(DATED_CLAIM, UNDATED_CLAIM)
    rc, out = run_lint_with_facts(undated)
    report(
        rc != 0 and "certificate issuer claim must include a date" in out,
        "undated Sectigo issuer claim is rejected",
        out,
    )

    rc, out = run_lint_with_facts(undated.replace(UNDATED_CLAIM, DATED_CLAIM))
    report(rc == 0, "same issuer claim passes once the sentence is dated", out)

    heading_ok = current.replace(
        "## 0. Update, Dec 19, 2026: Slack's main hosts picked the hybrid every try [LIVE]\n",
        "## 0. Update, Dec 19, 2026: Slack's main hosts picked the hybrid every try [LIVE]\n"
        + HEADING_CLAIM
        + "\n",
    )
    rc, out = run_lint_with_facts(heading_ok)
    report(rc == 0, "issuer claim under a dated ## heading is accepted", out)

    abbr_dated = current.replace(
        DATED_CLAIM,
        "On Dec. 2, 2026, the certificates returned belonged to the real public services "
        "(Sectigo for github.com, Let's Encrypt for slack.com), so the TLS handshake "
        "was with the real service.",
    )
    rc, out = run_lint_with_facts(abbr_dated)
    report(rc == 0, "issuer claim dated with an abbreviated month is accepted", out)

    maybe_dated = current.replace(
        DATED_CLAIM,
        "github.com certificate came from Sectigo, maybe. Rechecked Dec 2, 2026.",
    )
    rc, out = run_lint_with_facts(maybe_dated)
    report(
        rc != 0 and "certificate issuer claim must include a date" in out,
        "a word ending in a month prefix does not borrow the next sentence's date",
        out,
    )

    heading_missing = current.replace(
        "## 0. Update, Dec 19, 2026: Slack's main hosts picked the hybrid every try [LIVE]",
        "## 0. Slack hosts",
    ).replace(
        "## 0. Slack hosts\n",
        "## 0. Slack hosts\n" + HEADING_CLAIM + "\n",
    )
    rc, out = run_lint_with_facts(heading_missing)
    report(
        rc != 0 and "certificate issuer claim must include a date" in out,
        "issuer claim under an undated ## heading is rejected",
        out,
    )

    print(f"facts issuer-date tests: {pass_n} passed, {fail_n} failed")
    return 1 if fail_n else 0


if __name__ == "__main__":
    sys.exit(main())
