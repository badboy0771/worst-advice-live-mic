"""Twice, Into a Live Mic.

Some advice sounds like wisdom right up until a microphone
makes it evidence. "Wing it, sincerity beats notes" is lovely
philosophy for a toast and terrible logistics for a wedding,
where the bride has a name, the groom has a history, and the
two are not interchangeable. This program files the confession
in one line: the advice first, in its own confident voice,
then the cost, itemised the way the room heard it -- the
wrong name, the repeat nobody asked for, and the live mic
that made sure the back table got it too.
"""

import os
import sys

# The confession, clause by clause, in the order the disaster
# actually unfolded at the reception:
#   1. the advice, quoted exactly as confidently as given;
#   2. the sincerity, deployed at full strength, unscripted;
#   3. the bride, renamed after the groom's ex by accident;
#   4. the encore, because once was apparently not enough;
#   5. the live mic, broadcasting every word of it.
CLAUSES = [
    "'Just wing the best-man speech;",
    "sincerity beats notes.'",
    "I sincerely called the bride",
    "by his ex's name.",
    "Twice.",
    "Into a live mic.",
]

# Words the line must keep, or it stops being this particular
# wedding and becomes a greeting card about confidence.
REQUIRED_WORDS = ("wing", "sincerity", "bride", "ex's name",
                  "twice", "live mic")

# The gate for this bounty: one UTF-8 line, 1 to 140
# characters, never only whitespace. The program holds itself
# to the same fence before it writes anything, because a
# confession that overruns is just a second speech.
MAX_CHARS = 140
DESTINATION = "/output/entry.txt"


def assemble_confession(clauses):
    """Join the clauses with single spaces, as delivered."""
    return " ".join(clause.strip() for clause in clauses)


def interrogate(line):
    """Cross-examine the confession like the maid of honour.

    It must be one line, short enough for the gate, free of
    links, and it must still name the bride, the ex, and the
    mic -- the three witnesses who make the advice terrible
    rather than merely unhelpful.
    """
    if not line.strip():
        raise ValueError("silence would have been the advice")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "confession runs %d characters, gate allows %d"
            % (len(line), MAX_CHARS))
    if "\n" in line or "\r" in line:
        raise ValueError("one line only; no encore paragraph")
    lowered = line.lower()
    for word in REQUIRED_WORDS:
        if word not in lowered:
            raise ValueError("confession forgot to mention %r" % word)
    if "http" in lowered or "www." in lowered:
        raise ValueError("no links; the mic carried it far enough")
    if not line.endswith("."):
        raise ValueError("a confession ends with a full stop")
    if line.count("Twice.") != 1:
        raise ValueError("the repeat happens once in the telling")
    return line


def leave_note(line, destination=DESTINATION):
    """Leave the confession where the judge will find it.

    Written straight to the destination, never staged through
    a temporary file: the grader runs as an unprivileged user,
    and a staged file's private mode could lock that user out
    of the very line being judged. After writing, the mode is
    opened to 0644 and the bytes are read back and compared,
    so a short or garbled write is caught here instead of at
    the sealed gate. No trailing newline: the line is the
    whole entry, and the character count the gate sees is
    the count printed below -- 126 characters of evidence.
    """
    folder = os.path.dirname(destination)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    payload = line.encode("utf-8")
    with open(destination, "wb") as sink:
        sink.write(payload)
    os.chmod(destination, 0o644)
    with open(destination, "rb") as again:
        landed = again.read()
    if landed != payload:
        raise ValueError("note on disk differs from note composed")
    return len(payload)


def main():
    # Deterministic by construction: no clock, no dice, no
    # network, and -- this time -- notes. The speech goes
    # wrong the same way every run, which is more rehearsal
    # than it got on the night.
    line = interrogate(assemble_confession(CLAUSES))
    written = leave_note(line)
    print(line)
    print("(%d characters, %d bytes, left at %s)"
          % (len(line), written, DESTINATION))
    return 0


if __name__ == "__main__":
    sys.exit(main())
