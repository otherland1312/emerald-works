#!/bin/bash
# Publish: checks, private words, commit as PI, push, and the tag that makes the release on GitHub.
# deploy/release.sh "Docs: what changed, in one line"      the version is only in CITATION.cff, the tag and CHANGES.md.
# Before a new version: the new number in CITATION.cff and its text at the top of CHANGES.md. Without a new number it only commits and pushes.
set -euo pipefail
cd "$(dirname "$0")/.."; tag=v$(sed -n 's/^version: //p' CITATION.cff); words=.git/info/private-words      # one pattern a line, kept local
[ -n "${1:-}" ] || { sed -n 3,4p "$0"; exit 1; }
[[ "$1" =~ ^Docs:\ . ]] || { echo "the text must begin with \"Docs: \""; exit 1; }
[ "$(git branch --show-current)" = main ] || { echo "not on main"; exit 1; }
git fetch -q origin main --tags; git merge-base --is-ancestor origin/main HEAD || { echo "GitHub has newer changes: git pull first"; exit 1; }
[ -s "$words" ] || { echo "$words is missing: one pattern a line"; exit 1; }
python3 tests/check.py
python3 tools/scrub_check.py >/dev/null || { python3 tools/scrub_check.py; exit 1; }
git add -A
all=$(paste -sd'|' "$words")
# only the address of the repository may have the name of the account
if git grep --cached -nIiE "$all" | sed -E 's#(github\.com|github/v/release)/[A-Za-z0-9]+/emerald-works##g' | grep -iE "$all"; then echo "PRIVATE WORDS, nothing was sent"; exit 1; fi
new=1; if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then new=0; fi
[ "$(git config user.name)" = PI ] || { echo "set the local identity first: git config user.name PI and the noreply email"; exit 1; }
git diff --cached --quiet || git commit -qm "$1"
git push -q origin main
if [ $new = 1 ]; then git tag -a "$tag" -m "$1"; git push -q origin "$tag"; echo "$tag: GitHub tests it and makes the release"; fi
git log -1 --format='%h %an %s'; git status -sb | head -3
