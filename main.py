#!/usr/bin/env python3
"""Write the wallet's one honest line, the day after payday, to entry.txt.

The gate wants UTF-8 text of 1 to 200 characters on a single line, so the
line is validated before anything is written, written atomically via a
temporary file in the same directory, and read back to confirm the bytes on
disk match exactly. Output is deterministic: same line, every run.
"""

import os
import sys
import tempfile

MAX_CHARS = 200

# The wallet speaks for itself: fat at 9 a.m., emptied by named culprits
# (rent, the electric bill, one $94 "quick" Target run for toothpaste),
# left holding loyalty cards and a bus pass it cannot afford to reload.
LINE = (
    "At 9 a.m. I was fat with $2,340; by dinner, rent, the electric bill, "
    "and a $94 'quick' Target run for toothpaste left me hugging two "
    "loyalty cards and a bus pass I can't afford to reload."
)


def validate(line):
    """Enforce the gate: one non-blank line of at most MAX_CHARS characters."""
    if not line or not line.strip():
        raise ValueError("line must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, limit is {MAX_CHARS}")
    line.encode("utf-8")  # raises if not encodable
    return line


def write_atomically(path, text):
    """Write text to path atomically: temp file in the same dir, then rename."""
    directory = os.path.dirname(path)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main():
    line = validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    payload = line + "\n"
    write_atomically(target, payload)

    # Read back and confirm what landed on disk is exactly the payload.
    with open(target, "r", encoding="utf-8") as fh:
        on_disk = fh.read()
    if on_disk != payload:
        raise RuntimeError("read-back mismatch: entry.txt does not match the line")
    return 0


if __name__ == "__main__":
    sys.exit(main())
