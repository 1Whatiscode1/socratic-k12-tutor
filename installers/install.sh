#!/usr/bin/env bash
# One-click installer for socratic-k12-tutor (macOS / Linux)
# Usage:
#   bash installers/install.sh --target all --scope user [--install-tts]
#   bash installers/install.sh --target antigravity,codex,workbuddy --scope project

set -euo pipefail

TARGETS="all"
SCOPE="user"
PROJECT_DIR="$(pwd)"
INSTALL_TTS=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGETS="$2"; shift 2 ;;
    --scope) SCOPE="$2"; shift 2 ;;
    --project-dir) PROJECT_DIR="$2"; shift 2 ;;
    --install-tts) INSTALL_TTS=1; shift ;;
    -h|--help)
      echo "Usage: $0 [--target all|antigravity,codex,workbuddy,codebuddy,claude,cursor] [--scope user|project] [--project-dir DIR] [--install-tts]"
      exit 0 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILL_SRC="$REPO_ROOT/skills/socratic-k12-tutor"

if [[ ! -f "$SKILL_SRC/SKILL.md" ]]; then
  echo "Error: SKILL.md not found in $SKILL_SRC" >&2
  exit 1
fi

if [[ "$TARGETS" == "all" ]]; then
  PLATFORM_LIST=(antigravity codex workbuddy codebuddy claude cursor)
else
  IFS=',' read -r -a PLATFORM_LIST <<< "$TARGETS"
fi

dest_for() {
  local p="$1"
  local base="$HOME"
  [[ "$SCOPE" == "project" ]] && base="$PROJECT_DIR"
  case "$p" in
    antigravity)
      if [[ "$SCOPE" == "user" ]]; then echo "$base/.gemini/config/skills/socratic-k12-tutor"
      else echo "$base/.agents/skills/socratic-k12-tutor"; fi ;;
    codex)     echo "$base/.codex/skills/socratic-k12-tutor" ;;
    workbuddy) echo "$base/.workbuddy/skills/socratic-k12-tutor" ;;
    codebuddy) echo "$base/.codebuddy/skills/socratic-k12-tutor" ;;
    claude)    echo "$base/.claude/skills/socratic-k12-tutor" ;;
    cursor)    echo "$base/.cursor/skills/socratic-k12-tutor" ;;
    *) echo "Unsupported target: $p" >&2; exit 1 ;;
  esac
}

echo "=== Installing socratic-k12-tutor ($SCOPE scope) ==="
for p in "${PLATFORM_LIST[@]}"; do
  DEST="$(dest_for "$p")"
  mkdir -p "$(dirname "$DEST")"
  rm -rf "$DEST"
  cp -R "$SKILL_SRC" "$DEST"
  echo "  [OK] $p -> $DEST"
done

if [[ "$INSTALL_TTS" -eq 1 ]]; then
  echo ""
  echo "=== Installing optional neural TTS dependency (edge-tts) ==="
  python3 -m pip install -r "$SKILL_SRC/scripts/requirements-tts.txt" || \
    echo "[WARN] Failed to install edge-tts; browser Web Speech API fallback still works."
fi

echo ""
echo "Done! Restart or refresh your Agent client to activate socratic-k12-tutor."
