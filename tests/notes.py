"""The text of a release, from CHANGES.md. Usage: python3 tests/notes.py v1.2.3"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    version = sys.argv[1].lstrip("v")
    parts = re.split(r"(?m)^(?=## \d+\.\d+\.\d+, )", (ROOT / "CHANGES.md").read_text())
    for p in parts:
        if p.startswith(f"## {version}, "):
            print(p.split("\n", 1)[1].strip())
            return
    sys.exit(f"CHANGES.md has nothing about {version}")


if __name__ == "__main__":
    main()
