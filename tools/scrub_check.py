"""Fail if any file in the repo contains local paths, emails, keys or sealed-data markers."""
import os, pathlib, re, sys

PATTERNS = {
    "local path": re.compile(r"/home/|/tmp/|\.cache/|\.local/share"),
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"),
    "key or token": re.compile(r"(sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|api[_-]?key\s*[:=])", re.I),
    "sealed data": re.compile(r"split_private|confirm_ids", re.I),
}
ALLOW_EMAIL = set()
# Extra private words (host names, user names) come from the environment, comma separated, so they are not published here.
for w in filter(None, os.environ.get("SCRUB_EXTRA", "").split(",")):
    PATTERNS["private word " + str(len(PATTERNS))] = re.compile(re.escape(w), re.I)

root = pathlib.Path(__file__).resolve().parent.parent
bad = 0
for f in sorted(root.rglob("*")):
    if f.is_dir() or ".git" in f.parts or f.suffix in {".png"} or f.name == "scrub_check.py":
        continue
    text = f.read_text(errors="replace")
    for i, line in enumerate(text.splitlines(), 1):
        for label, pat in PATTERNS.items():
            for m in pat.finditer(line):
                if label == "email" and m.group(0) in ALLOW_EMAIL:
                    continue
                print(f"{f.relative_to(root)}:{i}: {label}: {m.group(0)}")
                bad += 1
print(f"{bad} problem(s)")
sys.exit(1 if bad else 0)
