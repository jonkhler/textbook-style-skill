#!/usr/bin/env bash
# Install the textbook-style skill. Usage: ./install.sh <command>
#   code [--copy]   Claude Code: link (or copy) the skill into the personal skill folder ~/.claude/skills
#   zip             Claude app: make dist/textbook-style.zip for upload in Customize > Skills
#   line            print the instruction line for the Claude app and for CLAUDE.md
#   claude-md       add the instruction line to ~/.claude/CLAUDE.md, if it is not there
#   test            build the test piece and run the checks
#   uninstall       remove the skill from ~/.claude/skills
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
NAME="textbook-style"
SRC="$ROOT/skills/$NAME"
SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
DEST="$SKILLS_DIR/$NAME"

case "${1:-help}" in
  code)
    mkdir -p "$SKILLS_DIR"
    if [ -e "$DEST" ] || [ -L "$DEST" ]; then
      if [ -L "$DEST" ]; then rm "$DEST"; else echo "A folder is at $DEST already. Run './install.sh uninstall' first."; exit 1; fi
    fi
    if [ "${2:-}" = "--copy" ]; then
      cp -R "$SRC" "$DEST"; echo "Copied the skill to $DEST. Run this command again after each change."
    else
      ln -s "$SRC" "$DEST"; echo "Linked $DEST -> $SRC. A change in this repository applies at once."
    fi
    echo "Start a new Claude Code session to load the skill."
    ;;
  zip)
    mkdir -p "$ROOT/dist"; rm -f "$ROOT/dist/$NAME.zip"
    (cd "$ROOT/skills" && zip -qr "$ROOT/dist/$NAME.zip" "$NAME" -x '*/__pycache__/*' '*.pyc' '*.DS_Store')
    echo "Made $ROOT/dist/$NAME.zip"
    echo "Upload it in the Claude app: Customize > Skills. Upload it again after each change."
    ;;
  line)
    cat "$ROOT/instruction-line.md"
    ;;
  claude-md)
    FILE="$HOME/.claude/CLAUDE.md"; mkdir -p "$(dirname "$FILE")"; touch "$FILE"
    if grep -qF "use the textbook-style skill" "$FILE"; then echo "The line is in $FILE already."
    else printf '\n%s' "$(cat "$ROOT/instruction-line.md")" >> "$FILE"; echo "" >> "$FILE"; echo "Added the line to $FILE."; fi
    ;;
  test)
    bash "$ROOT/tests/run.sh"
    ;;
  uninstall)
    if [ -L "$DEST" ]; then rm "$DEST"; echo "Removed the link $DEST."
    elif [ -d "$DEST" ] && [ -f "$DEST/SKILL.md" ]; then rm -r "$DEST"; echo "Removed the folder $DEST."
    else echo "No skill is at $DEST."; fi
    ;;
  *)
    sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'
    ;;
esac
