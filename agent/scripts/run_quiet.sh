#!/usr/bin/env bash
# Run a bot without getting in the way of the person using this laptop.
#   - Pause switch:  touch ~/.cv-bots-pause   (resume: rm ~/.cv-bots-pause)
#   - macOS: taskpolicy -c utility = lower CPU/IO priority, prefers efficiency cores.
#   - macOS: focus_guard.py gives keyboard focus back whenever a bot Chrome takes it.
#   - Elsewhere: nice only.
set -uo pipefail
if [ -f "$HOME/.cv-bots-pause" ]; then
  echo "::notice::bots paused (~/.cv-bots-pause exists) - skipping $*"
  exit 0
fi
export CV_QUIET_WINDOW="${CV_QUIET_WINDOW:-1}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

GUARD_PID=""
if [ "$(uname)" = "Darwin" ] && [ "$CV_QUIET_WINDOW" = "1" ]; then
  python3 -c "import AppKit" 2>/dev/null || \
    python3 -m pip install -q --disable-pip-version-check pyobjc-framework-Cocoa >/dev/null 2>&1 || true
  python3 -u "$HERE/focus_guard.py" --parent $$ &
  GUARD_PID=$!
fi
trap '[ -n "$GUARD_PID" ] && kill "$GUARD_PID" 2>/dev/null' EXIT

if command -v taskpolicy >/dev/null 2>&1; then
  taskpolicy -c utility nice -n 10 "$@"
else
  nice -n 10 "$@"
fi
