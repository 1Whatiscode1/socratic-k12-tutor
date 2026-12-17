#!/usr/bin/env bash
# One-click updater for installed socratic-k12-tutor skills (macOS / Linux)
# Usage:
#   bash installers/update.sh [--local-only] [--install-tts]

set -euo pipefail

LOCAL_ONLY=0
INSTALL_TTS=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --local-only) LOCAL_ONLY=1; shift ;;
    --install-tts) INSTALL_TTS=1; shift ;;
    -h|--help)
      echo "Usage: $0 [--local-only] [--install-tts]"
      exit 0 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILL_SRC="$REPO_ROOT/skills/socratic-k12-tutor"
MANIFEST="$REPO_ROOT/plugin.json"

if [[ ! -f "$SKILL_SRC/SKILL.md" ]]; then
  echo "Error: SKILL.md not found in $SKILL_SRC" >&2
  exit 1
fi

if [[ "$LOCAL_ONLY" -eq 0 && -d "$REPO_ROOT/.git" ]]; then
  if git -C "$REPO_ROOT" remote get-url origin >/dev/null 2>&1; then
    echo "=== Pulling latest socratic-k12-tutor from GitHub ==="
    git -C "$REPO_ROOT" pull --ff-only origin main || echo "[WARN] git pull failed; continuing with local files."
  fi
fi

VERSION="unknown"
if [[ -f "$MANIFEST" ]] && command -v python3 >/dev/null 2>&1; then
  VERSION="$(python3 -c "import json; print(json.load(open('$MANIFEST', encoding='utf-8')).get('version','unknown'))")"
fi

NAMES=("WorkBuddy" "Antigravity" "Codex" "CodeBuddy" "Claude Code" "Cursor")
PATHS=(
  "$HOME/.workbuddy/skills/socratic-k12-tutor"
  "$HOME/.gemini/config/skills/socratic-k12-tutor"
  "$HOME/.codex/skills/socratic-k12-tutor"
  "$HOME/.codebuddy/skills/socratic-k12-tutor"
  "$HOME/.claude/skills/socratic-k12-tutor"
  "$HOME/.cursor/skills/socratic-k12-tutor"
)

echo "=== Updating installed socratic-k12-tutor (v$VERSION) ==="
UPDATED=0
for i in "${!PATHS[@]}"; do
  DEST="${PATHS[$i]}"
  if [[ -d "$DEST" ]]; then
    rm -rf "$DEST"
    cp -R "$SKILL_SRC" "$DEST"
    echo "  [UPDATED] ${NAMES[$i]} -> $DEST (v$VERSION)"
    UPDATED=$((UPDATED + 1))
  fi
done

if [[ "$UPDATED" -eq 0 ]]; then
  echo "  No existing user-level installations found. Installing defaults..."
  bash "$SCRIPT_DIR/install.sh" --target antigravity,codex,workbuddy --scope user
fi

if [[ "$INSTALL_TTS" -eq 1 ]]; then
  python3 -m pip install -U -r "$SKILL_SRC/scripts/requirements-tts.txt" || true
fi

echo ""
echo "Done! Updated $UPDATED installation(s) to v$VERSION. Start a new chat session to activate."
