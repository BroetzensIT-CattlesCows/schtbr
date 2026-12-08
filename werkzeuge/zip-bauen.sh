#!/usr/bin/env bash
# Baut dist/schtbr.zip mit dem Wurzelordner schtbr/ aus skills/schtbr – zum Hochladen als Skill in claude.ai.
# Aufruf: bash werkzeuge/zip-bauen.sh
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
quelle="$repo/skills/schtbr"
ziel="$repo/dist/schtbr.zip"

[ -f "$quelle/SKILL.md" ] || { echo "FEHLER: $quelle/SKILL.md fehlt" >&2; exit 1; }
mkdir -p "$repo/dist"
arbeit="$(mktemp -d)"
trap 'rm -rf "$arbeit"' EXIT

mkdir "$arbeit/schtbr"
(cd "$quelle" && tar --exclude='__pycache__' --exclude='*.pyc' -cf - .) | (cd "$arbeit/schtbr" && tar -xf -)

rm -f "$ziel"
if command -v zip >/dev/null 2>&1; then
  (cd "$arbeit" && zip -qr "$ziel" schtbr)
else
  (cd "$arbeit" && python3 -I -m zipfile -c "$ziel" schtbr)
fi
echo "$ziel"
