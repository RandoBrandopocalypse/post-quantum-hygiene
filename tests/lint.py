#!/usr/bin/env python3
"""Offline structure checks for the skill pack (standard library only, no network).

Checks: every skill folder has a SKILL.md whose frontmatter name matches the folder and has a
description; every relative Markdown link resolves inside the repo; shell scripts parse and are
executable. CI also runs shellcheck and `node --check` (see .github/workflows/lint.yml).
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

print(f"lint: {len(skills)} skills checked, {len(problems)} problem(s)")
for p in problems:
    print(" -", p)
sys.exit(1 if problems else 0)
