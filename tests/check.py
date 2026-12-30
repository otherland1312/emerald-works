"""Quick checks for Emerald Works. They need only Python 3 and run in seconds.

1. Every relative link in a Markdown file points to a file or folder that exists.
2. The hand-written pages have no em dashes and no semicolons (house style).
3. Every JSON file can be read, and every Python file compiles.
4. The version in CITATION.cff is the newest version in CHANGES.md.

Usage: python3 tests/check.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HAND_WRITTEN = ["README.md", "METHOD.md", "DATA.md", "CHANGES.md", *[str(p.relative_to(ROOT)) for p in ROOT.glob("studies/*/SUMMARY.md")]]
problems = []


def files(pattern):
    return [p for p in ROOT.rglob(pattern) if ".git" not in p.parts]


def links():
    pat = re.compile(r"\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\"")
    for md in files("*.md"):
        text = re.sub(r"```.*?```", "", md.read_text(), flags=re.S)
        for m in pat.finditer(text):
            target = (m[1] or m[2]).split("#")[0]
            if not target or re.match(r"[a-z]+:", target):
                continue
            if not (md.parent / target).exists():
                problems.append(f"{md.relative_to(ROOT)}: link to a missing file: {target}")


def style():
    for name in HAND_WRITTEN:
        for i, line in enumerate((ROOT / name).read_text().splitlines(), 1):
            if "\u2014" in line or ";" in line:
                problems.append(f"{name}:{i}: em dash or semicolon")


def readable():
    for f in files("*.json"):
        try:
            json.loads(f.read_text())
        except ValueError as e:
            problems.append(f"{f.relative_to(ROOT)}: not valid JSON: {e}")
    for f in files("*.py"):
        try:
            compile(f.read_text(), str(f), "exec")
        except SyntaxError as e:
            problems.append(f"{f.relative_to(ROOT)}: does not compile: {e}")


def version():
    cff = re.search(r"(?m)^version: (\S+)", (ROOT / "CITATION.cff").read_text())
    top = re.search(r"(?m)^## (\d+\.\d+\.\d+), ", (ROOT / "CHANGES.md").read_text())
    if not cff or not top or cff[1] != top[1]:
        problems.append(f"CITATION.cff version {cff and cff[1]} is not the newest version in CHANGES.md ({top and top[1]})")


for check in (links, style, readable, version):
    check()
print("\n".join(problems) or "all quick checks passed")
sys.exit(1 if problems else 0)
