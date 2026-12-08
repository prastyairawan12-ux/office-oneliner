#!/usr/bin/env python3
"""Office one-liner entry.

Writes the chosen one-liner exactly to /output/entry.txt.
The entry text, its length, and its sha256 are pinned here so any
accidental edit fails loudly instead of silently submitting a
different line.
"""

import hashlib
import os
import stat
import sys

ENTRY = "My calendar is a crime scene: every meeting is a suspect and none of them has an alibi."
EXPECTED_LENGTH = 87
EXPECTED_SHA256 = "ae898c7e6051650ad9ed0b445c8b5342dd9b964b8548a64def1a8442ec8f6ce3"

OUTPUT_PATH = "/output/entry.txt"


def fail(message: str) -> int:
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def main() -> int:
    # Guard the pinned entry against accidental edits.
    if len(ENTRY) != EXPECTED_LENGTH:
        return fail(f"entry length {len(ENTRY)} != expected {EXPECTED_LENGTH}")
    if "\n" in ENTRY or "\r" in ENTRY:
        return fail("entry must not contain a newline")
    if ENTRY != ENTRY.strip():
        return fail("entry must not have leading or trailing whitespace")

    data = ENTRY.encode("utf-8")
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        return fail("entry sha256 does not match the pinned value")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as f:
        f.write(data)
    os.chmod(OUTPUT_PATH, 0o644)

    # Verify after write: read back, compare byte-for-byte, and re-stat.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        return fail("verification failed: entry.txt does not match expected bytes")
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        return fail("verification failed: entry.txt sha256 mismatch")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        return fail(f"output mode {oct(mode)} != 0o644")

    print(f"Wrote {len(written)} bytes to {OUTPUT_PATH} "
          f"(sha256 {EXPECTED_SHA256}, mode 0644)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
