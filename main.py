#!/usr/bin/env python3
"""Excuse Train Door entry."""
import os, sys
TEXT = "Sorry I'm late — I held the train door for a stranger, and the train, in gratitude, held me for twenty minutes."
LIMIT = 200
def main():
    assert 1 <= len(TEXT) <= LIMIT
    dest = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.txt"
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as h:
        h.write(TEXT + "\n")
if __name__ == "__main__":
    main()
