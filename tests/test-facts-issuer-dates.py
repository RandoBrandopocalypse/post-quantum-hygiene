#!/usr/bin/env python3
"""Offline tests for dated FACTS.md certificate-issuer claims."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINT = ROOT / "tests" / "lint.py"
FACTS = ROOT / "FACTS.md"

OLD_LINE = (
    "Vantage-point caveat [LIVE]: probes were run from one network location. "
    "The certificates returned belonged to the real public services "
    "(Sectigo for github.com, Let's Encrypt for slack.com), so the TLS handshake "
    "was with the real service."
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


def load_lint():
    spec = importlib.util.spec_from_file_location("lint", LINT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    lint = load_lint()
    old_problems = lint.facts_issuer_date_problems(OLD_LINE)
    report(bool(old_problems), "undated Sectigo issuer claim is rejected", "; ".join(old_problems))

    dated = OLD_LINE.replace(
        "The certificates returned",
        "On Dec 2, 2026, the certificates returned",
    )
    report(
        not lint.facts_issuer_date_problems(dated),
        "same issuer claim passes once the sentence is dated",
    )

    heading_dated = (
        "## 0. Update, Dec 19, 2026: Slack hosts\n"
        "The slack.com certificate came from Let's Encrypt, a public CA.\n"
    )
    report(
        not lint.facts_issuer_date_problems(heading_dated),
        "issuer claim under a dated ## heading is accepted",
    )

    current = lint.facts_issuer_date_problems(FACTS.read_text(encoding="utf-8"))
    report(not current, "current FACTS.md issuer claims are dated", "; ".join(current))

    print(f"facts issuer-date tests: {pass_n} passed, {fail_n} failed")
    return 1 if fail_n else 0


if __name__ == "__main__":
    sys.exit(main())
