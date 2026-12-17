#!/usr/bin/env python3
"""Explain Your Job to Grandma in One Line — entry program.

Writes a single sentence to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR)
explaining one modern job so a grandma understands it AND laughs.

The job: an AI trainer — someone who teaches computers to talk.
Beat 1 (setup): I teach computers to talk politely.
Beat 2 (reversal): the teaching is mostly scolding rude words out of them.
Counted consequence: ten million strangers' rude words, before breakfast —
a kitchen-table image (grandma scolding) with a concrete number attached.

Gate enforced in code before writing:
  * 1-200 UTF-8 characters, not only whitespace
  * at most 25 words
  * exactly one sentence (a single terminal period, at the end)

Deterministic, standard library only, no network, no input files.
"""

import os
import sys

# The one-liner. 20 words, one sentence, plain words throughout.
LINE = (
    "I teach computers to talk politely, which mostly means scolding "
    "ten million strangers' rude words out of them before breakfast."
)

MAX_CHARS = 200
MAX_WORDS = 25


def validate(line):
    """Check the line against the competition gate. Returns a list of problems."""
    problems = []
    if not line or not line.strip():
        problems.append("line is empty or only whitespace")
    if len(line) > MAX_CHARS:
        problems.append("line is %d chars, over the %d limit" % (len(line), MAX_CHARS))
    words = line.split()
    if len(words) > MAX_WORDS:
        problems.append("line is %d words, over the %d limit" % (len(words), MAX_WORDS))
    # Exactly one sentence: one terminal mark, and it ends the line.
    terminators = sum(line.count(mark) for mark in ".!?")
    if terminators != 1 or not line.rstrip().endswith("."):
        problems.append("line is not exactly one sentence")
    return problems


def main():
    problems = validate(LINE)
    if problems:
        for problem in problems:
            print("gate FAIL: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    os.chmod(out_dir, 0o755)

    out_path = os.path.join(out_dir, "entry.txt")
    # umask 022 so the file is world-readable (the grader reads it as
    # another user); chmod explicitly after writing, to be certain.
    old_umask = os.umask(0o022)
    try:
        with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(LINE + "\n")
    finally:
        os.umask(old_umask)
    os.chmod(out_path, 0o644)

    # Read back what was written and re-validate it: the file the judge
    # reads must be byte-identical to the validated line.
    with open(out_path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != LINE + "\n":
        print("gate FAIL: written file differs from the validated line", file=sys.stderr)
        return 1
    if validate(written.rstrip("\n")):
        print("gate FAIL: written file fails re-validation", file=sys.stderr)
        return 1

    print("wrote %s (%d chars, %d words)" % (out_path, len(LINE), len(LINE.split())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
