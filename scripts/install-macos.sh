#!/usr/bin/env bash
set -euo pipefail

CLEAN=0
if [ "${1:-}" = "--clean" ]; then
  CLEAN=1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
DEST="${HOME}/.gemini/config/plugins/neon-crew"

if [ "$CLEAN" -eq 1 ] && [ -d "$DEST" ]; then
  rm -rf "$DEST"
fi
mkdir -p "$DEST"

cp "$REPO_ROOT/plugin.json" "$REPO_ROOT/README.md" "$REPO_ROOT/LICENSE" "$DEST/"
rm -rf "$DEST/assets" "$DEST/skills" "$DEST/rules"
cp -R "$REPO_ROOT/assets" "$DEST/assets"
cp -R "$REPO_ROOT/skills" "$DEST/skills"

echo "Installed neon-crew to $DEST"
echo "Skills:"
for d in "$DEST"/skills/*/; do
  echo "  /$(basename "$d")"
done
echo "Fully quit and restart Antigravity so the plugin and slash commands appear globally."
