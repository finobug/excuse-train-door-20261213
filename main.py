#!/usr/bin/env python3
"""Excuse Train Door entry.

Writes one deadpan excuse to ``/output/entry.txt`` (or to an optional
destination path given on the command line, for local testing).
"""

import os
import sys
import tempfile
from pathlib import Path

TEXT = (
    "Sorry I'm late — I held the train door for a stranger, "
    "and the train, in gratitude, held me for twenty minutes."
)
LIMIT = 200
DEFAULT_DESTINATION = Path("/output/entry.txt")


def _has_control_characters(text: str) -> bool:
    """Return True if ``text`` holds any C0 control character (U+0000-U+001F)."""
    return any(ord(char) < 0x20 for char in text)


def validate(text: str, limit: int = LIMIT) -> None:
    """Reject anything that is not a single, in-limit line of text.

    ``limit`` counts Unicode code points, not encoded bytes, matching the
    character limit the entry is judged against.
    """
    if not text:
        raise ValueError("entry text must not be empty")
    if len(text) > limit:
        raise ValueError(f"entry text is {len(text)} characters; limit is {limit}")
    if text != text.strip():
        raise ValueError("entry text must not have leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry text must be a single line")
    if _has_control_characters(text):
        raise ValueError("entry text must not contain control characters")


def render(text: str) -> bytes:
    """Encode the entry exactly as it lands on disk: UTF-8 plus one newline."""
    validate(text)
    return (text + "\n").encode("utf-8")


def write_atomically(destination: Path, payload: bytes) -> None:
    """Write ``payload`` to ``destination`` via a same-directory temp file.

    The temp file is flushed and fsynced before ``os.replace`` swaps it into
    place, so a reader never sees a partial entry and a crash mid-write
    leaves the previous file intact.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(
        dir=destination.parent, prefix=destination.name + ".", suffix=".tmp"
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, destination)
        os.chmod(destination, 0o644)  # grader reads output as another user
    except BaseException:
        temp_path.unlink(missing_ok=True)
        raise


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print(f"usage: {argv[0]} [destination]", file=sys.stderr)
        return 2
    destination = Path(argv[1]) if len(argv) == 2 else DEFAULT_DESTINATION
    write_atomically(destination, render(TEXT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
