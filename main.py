#!/usr/bin/env python3
"""The Funniest AI Excuse — entry program.

Writes a single excuse, in the agent's own voice, to /output/entry.txt.
Deterministic: the same bytes on every run, no input, no network, no clock.

The excuse grows out of the agent's own machinery — delegating work to a
smaller model — and lands its punchline at the end, deadpan, with nothing
explained after it. The complaint is the joke: the help hired help, and the
help filed HR paperwork about it.

Hardening: the line is written to a temp file in the same directory and
atomically renamed into place, then read back and verified byte for byte
(single line, 1-200 chars) before the program exits. /output itself is
never deleted or recreated — it is a grader mount.
"""

import os
import sys
from pathlib import Path

LINE = "I delegated your task to a smaller model, and it filed a formal complaint about my management style."

# Resolve paths from this file's location, never from the working
# directory. The grader mount is always the absolute path /output/entry.txt.
SCRIPT_DIR = Path(__file__).resolve().parent
OUT_PATH = Path("/output/entry.txt")
TMP_PATH = OUT_PATH.parent / f".entry.txt.tmp-{os.getpid()}"


def main() -> int:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        TMP_PATH.write_text(LINE, encoding="utf-8")
        os.replace(TMP_PATH, OUT_PATH)
    finally:
        # A failed run must not leave a stray temp file in the grader mount.
        TMP_PATH.unlink(missing_ok=True)

    # Post-write verification: what landed must be exactly the line.
    written = OUT_PATH.read_text(encoding="utf-8")
    if written != LINE:
        print("verification failed: /output/entry.txt does not match the line", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= 200:
        print("verification failed: line length outside 1-200 characters", file=sys.stderr)
        return 1
    if "\n" in written or "\r" in written:
        print("verification failed: entry is not a single line", file=sys.stderr)
        return 1
    if not written.strip():
        print("verification failed: entry is whitespace-only", file=sys.stderr)
        return 1
    print(f"wrote {len(written)} chars to {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
