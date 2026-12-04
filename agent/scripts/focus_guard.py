#!/usr/bin/env python3
"""Keep bot Chrome windows from taking keyboard focus on the shared laptop (macOS only).

Problem (measured 2026-12-04): every Playwright Chrome launch / new tab makes Chrome the
frontmost app, and it stays frontmost for the whole run even when minimized. Keys typed
in the trading app could go to the bot instead.

Fix: while a bot runs, poll the frontmost app a few times per second. If it is an
AUTOMATION Chrome (Playwright/patchright start Chrome with --remote-debugging-pipe; the
user's own Chrome never has it), give focus back to the last app the user had in front.
The user's own apps and own Chrome are never touched. No-op on non-macOS.

Started/stopped by run_quiet.sh around each bot. Disable with CV_QUIET_WINDOW=0.
Usage: focus_guard.py --parent PID   (exits when PID is gone)
"""
import argparse
import os
import subprocess
import sys
import time

POLL_SEC = 0.25
AUTOMATION_MARKS = ('--remote-debugging-pipe', '--enable-automation')


def _front_pid() -> int:
    try:
        asn = subprocess.run(['lsappinfo', 'front'], capture_output=True, text=True, timeout=2).stdout.strip()
        out = subprocess.run(['lsappinfo', 'info', '-only', 'pid', asn], capture_output=True, text=True,
                             timeout=2).stdout
        return int(out.strip().split('=')[-1])
    except Exception:
        return 0


def _is_automation(pid: int, cache: dict) -> bool:
    if pid not in cache:
        try:
            cmd = subprocess.run(['ps', '-o', 'command=', '-p', str(pid)], capture_output=True, text=True,
                                 timeout=2).stdout
        except Exception:
            cmd = ''
        cache[pid] = any(m in cmd for m in AUTOMATION_MARKS)
    return cache[pid]


def _activator():
    """Return f(pid)->bool that activates an app by PID, or None if impossible here."""
    try:
        from AppKit import NSApplicationActivateIgnoringOtherApps, NSRunningApplication

        def act(pid: int) -> bool:
            app = NSRunningApplication.runningApplicationWithProcessIdentifier_(pid)
            return bool(app) and bool(app.activateWithOptions_(NSApplicationActivateIgnoringOtherApps))
        return act
    except Exception:
        return None


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--parent', type=int, required=True)
    args = ap.parse_args()
    if sys.platform != 'darwin' or os.environ.get('CV_QUIET_WINDOW', '1') != '1':
        return 0
    act = _activator()
    if act is None:
        print('focus-guard: pyobjc (AppKit) missing - cannot return focus', flush=True)
        return 0
    cache, user_pid, returned = {}, 0, 0
    first = _front_pid()
    if first and not _is_automation(first, cache):
        user_pid = first
    while _alive(args.parent):
        pid = _front_pid()
        if pid:
            if not _is_automation(pid, cache):
                user_pid = pid
            elif user_pid and _alive(user_pid) and act(user_pid):
                returned += 1
        time.sleep(POLL_SEC)
    print(f'focus-guard: gave focus back {returned} time(s)', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
