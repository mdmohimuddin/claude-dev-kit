#!/usr/bin/env bash
# tools/newspec.sh NNN-short-name  → specs/NNN-short-name/{spec,plan,tasks,checklist}.md from the template
set -euo pipefail
[ $# -eq 1 ] || { echo "usage: $0 NNN-short-name"; exit 1; }
here="$(cd "$(dirname "$0")/.." && pwd)"; dst="$here/specs/$1"
[ -e "$dst" ] && { echo "exists: $dst"; exit 1; }
mkdir -p "$dst"; for f in spec plan tasks checklist; do sed "s/<name>/$1/" "$here/specs/_template/$f.md" > "$dst/$f.md"; done
echo "✔ $dst"
