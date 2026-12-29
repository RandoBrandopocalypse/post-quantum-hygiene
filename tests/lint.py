#!/usr/bin/env python3
"""Offline structure checks for the skill pack (standard library only, no network).

Checks: every skill folder has a SKILL.md whose frontmatter name matches the folder and has a
description; every relative Markdown link resolves inside the repo; shell scripts parse and are
executable; FACTS.md section numbers are unique consecutive integers; the README status line and
"facts in 5 lines" heading name the latest FACTS.md update date; FACTS.md sentences that name a
certificate issuer for a host include a date in that sentence or in the current ## heading;
the README status line names the latest RELEASES.md version and either lists every RELEASES.md
version or points to RELEASES.md.
CI also runs shellcheck and `node --check` (see .github/workflows/lint.yml).
The live-network facts suite is separate: tests/run-tests.sh.
"""
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
problems = []

FENCED = re.compile(r"^(```|~~~).*?^\1", re.S | re.M)
INLINE = re.compile(r"`[^`\n]*`")
LINK = re.compile(r"\]\(\s*<?([^)\s>#]+)[^)]*\)")


def frontmatter(text):
    """Return (name, description) from the leading YAML block, or None."""
    m = re.match(r"---\n(.*?)\n---\n", text.replace("\r\n", "\n"), re.S)
    if not m:
        return None
    name = re.search(r"^name:[ \t]*(\S+)[ \t]*$", m.group(1), re.M)
    desc = re.search(r"^description:(.*?)(?=^\S|\Z)", m.group(1), re.M | re.S)
    desc_text = re.sub(r"^[>|]-?", "", desc.group(1).strip()) if desc else ""
    return (name.group(1).strip("'\"") if name else None, " ".join(desc_text.split()))


skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
if not skills:
    problems.append("skills/: no skill folders found")
for d in skills:
    f = d / "SKILL.md"
    if not f.exists():
        problems.append(f"{d.name}: missing SKILL.md")
        continue
    fm = frontmatter(f.read_text(encoding="utf-8"))
    if not fm or fm[0] != d.name or len(fm[1]) < 20:
        problems.append(f"{d.name}: frontmatter name must equal the folder and description must be present")

for md in ROOT.rglob("*.md"):
    if ".git" in md.parts:
        continue
    text = INLINE.sub("", FENCED.sub("", md.read_text(encoding="utf-8")))
    for link in (unquote(m.group(1)) for m in LINK.finditer(text)):
        if re.match(r"(?i)(https?:|mailto:)", link):
            continue
        base = ROOT if link.startswith("/") else md.parent
        target = (base / link.lstrip("/")).resolve()
        if not target.is_relative_to(ROOT) or not target.exists():
            problems.append(f"{md.relative_to(ROOT)}: broken link {link}")

for sh in ROOT.rglob("*.sh"):
    if ".git" in sh.parts:
        continue
    if subprocess.run(["bash", "-n", str(sh)]).returncode:
        problems.append(f"{sh.relative_to(ROOT)}: bash -n failed")
    if not sh.stat().st_mode & 0o111:
        problems.append(f"{sh.relative_to(ROOT)}: not executable")

MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS = {name.lower(): i for i, name in enumerate(MONTH_ABBR, 1)}
DATE = re.compile(
    r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2}),\s+(\d{4})\b",
    re.I,
)


def parse_dates(text):
    """Return (year, month, day) tuples found in text."""
    found = []
    for mon, day, year in DATE.findall(text):
        found.append((int(year), MONTHS[mon[:3].lower()], int(day)))
    return found


ISSUER_CLAIM = re.compile(
    r"(Sectigo|Let's Encrypt|issuer CN=).{0,120}(github\.com|slack\.com|api\.github\.com)"
    r"|(github\.com|slack\.com|api\.github\.com).{0,120}(Sectigo|Let's Encrypt|issuer CN=)"
    r"|certificate came from",
    re.I,
)


MONTH_ABBR_DOT = re.compile(
    r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|"
    r"Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.",
    re.I,
)


def facts_sentences(line):
    """Split a line into sentences without breaking on month abbreviations."""
    protected = MONTH_ABBR_DOT.sub(lambda match: match.group(0)[:-1] + "\u2024", line)
    return [part.replace("\u2024", ".") for part in re.split(r"(?<=\.)\s+", protected)]


def release_versions(releases):
    """Return version ids from the RELEASES.md table, in file order."""
    return re.findall(r"^\| (v\d+\.\d+) \|", releases, re.M)


def status_names_version(status, version):
    """True when status names this version id, not a longer id that contains it."""
    return re.search(
        rf"(?<![0-9A-Za-z.]){re.escape(version)}(?!\d)(?!\.\d)",
        status,
    ) is not None


def readme_status_release_problems(status, releases):
    """README status must name the latest release and not drop earlier ones."""
    found = []
    versions = release_versions(releases)
    if not versions:
        found.append("RELEASES.md: no version rows found")
        return found
    latest = versions[-1]
    if not status_names_version(status, latest):
        found.append(
            f"README.md: status line must name the latest RELEASES.md version ({latest})"
        )
    if "RELEASES.md" not in status:
        missing = [
            version for version in versions if not status_names_version(status, version)
        ]
        if missing:
            found.append(
                "README.md: status line must list every RELEASES.md version "
                f"or point to RELEASES.md; missing {missing}"
            )
    return found


def facts_issuer_date_problems(facts):
    """FACTS.md issuer claims must be dated in the sentence or the current ## heading."""
    found = []
    heading = ""
    for raw_line in facts.splitlines():
        if raw_line.startswith("## "):
            heading = raw_line
        for sentence in facts_sentences(raw_line):
            if not ISSUER_CLAIM.search(sentence):
                continue
            if parse_dates(sentence) or parse_dates(heading):
                continue
            found.append(
                "FACTS.md: certificate issuer claim must include a date in the "
                f"same sentence or its ## heading: {sentence.strip()}"
            )
    return found


facts_path = ROOT / "FACTS.md"
readme_path = ROOT / "README.md"
releases_path = ROOT / "RELEASES.md"
if facts_path.exists() and readme_path.exists():
    facts = facts_path.read_text(encoding="utf-8")
    readme = readme_path.read_text(encoding="utf-8")
    status = next((ln for ln in readme.splitlines() if ln.startswith("**Status:**")), "")
    if releases_path.exists():
        problems.extend(
            readme_status_release_problems(status, releases_path.read_text(encoding="utf-8"))
        )
    else:
        problems.append("RELEASES.md is missing")
    raw_nums = re.findall(r"^## (\d+)\.", facts, re.M)
    if not raw_nums:
        problems.append("FACTS.md: no numbered ## sections found")
    else:
        if any(n != str(int(n)) for n in raw_nums):
            problems.append("FACTS.md: section numbers must not be zero-padded")
        nums = [int(n) for n in raw_nums]
        expected = list(range(nums[0], nums[0] + len(nums)))
        if nums != expected:
            problems.append(
                "FACTS.md: section numbers must be unique and consecutive, "
                f"got {raw_nums}"
            )
    problems.extend(facts_issuer_date_problems(facts))
    update_dates = []
    for line in facts.splitlines():
        if re.match(r"^## \d+\. Update,", line):
            update_dates.extend(parse_dates(line))
    if update_dates:
        year, month, day = max(update_dates)
        latest = f"{MONTH_ABBR[month - 1]} {day}, {year}"
        heading = next((ln for ln in readme.splitlines() if ln.startswith("## The facts in 5 lines")), "")
        status_facts = " ".join(
            sentence for sentence in re.split(r"(?<=\.)\s+", status)
            if re.search(r"facts|tested|re-tested", sentence, re.I)
        )
        if not status:
            problems.append("README.md: missing **Status:** line")
        elif latest not in status_facts:
            problems.append(
                "README.md: status sentences about when the facts were tested "
                f"must name the latest FACTS.md update date ({latest})"
            )
        if not heading:
            problems.append('README.md: missing "The facts in 5 lines" heading')
        elif latest not in heading:
            problems.append(
                f'README.md: "facts in 5 lines" heading must name the latest FACTS.md update date ({latest})'
            )
else:
    problems.append("FACTS.md or README.md is missing")

print(f"lint: {len(skills)} skills checked, {len(problems)} problem(s)")
for p in problems:
    print(" -", p)
sys.exit(1 if problems else 0)
