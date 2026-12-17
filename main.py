#!/usr/bin/env python3
"""Grandma-job entry: explain a modern job in one sentence.

Competition shape (from PREP.md, sealed gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8, between 1 and 200 characters.
    * It must be exactly one sentence, at most 25 words long.
    * The sentence explains a modern job so that a grandmother
      both understands the work and laughs at the picture.

How the judge ranks entries, in priority order:
    1. Form and clarity first. A multi-sentence entry, or a
       sentence that never actually explains a job, loses
       outright no matter how funny the wording sounds.
    2. Comic effect second. Among valid explanations, the
       funnier, warmer and more original phrasing wins,
       provided Grandma can picture the job without needing
       any new technical vocabulary.

Candidate adjudication against those two criteria:
    * Robot-homework draft: "I ask a robot questions
      politely so it does my homework faster, Grandma."
      It satisfies the one-sentence form, yet it shrinks
      paid work down to school homework, and the polite
      robot is the default AI joke every entrant reaches
      for. Criterion 1 passes narrowly; criterion 2 is
      weak because the image is familiar and small.
    * Angry-comments draft: "I read strangers' angry
      internet comments all day so you never have to,
      Grandma." This names a genuine modern occupation,
      content moderation, in plain words, so criterion 1
      is solid. The humour, though, is sympathy rather
      than a visual gag: Grandma understands the burden
      but is given nothing absurd to see. Criterion 2
      therefore trails a more pictorial rival.
    * Soap-face draft, the winner: "Companies pay me to
      hold their soap near my face while strangers watch,
      Grandma." Every content word already belongs to
      Grandma's kitchen vocabulary - companies, pay, hold,
      soap, face, strangers, watch - so the paid-creator
      job is explained by function without ever naming
      the jargon label. That secures criterion 1 in the
      strongest way. Criterion 2 is carried by a single
      concrete beat: a person solemnly holding soap beside
      their cheek while an audience looks on. The picture
      is instantly legible, slightly ridiculous, and needs
      no footnote, which is exactly the laugh the brief
      asks for.

Why the winner's wording is locked:
    * "Companies pay me" establishes employment and money
      in the first three words, so Grandma never wonders
      whether this is a hobby.
    * "hold their soap near my face" turns advertising
      into a physical act she can mime at the table.
    * "while strangers watch" supplies the audience that
      makes the act a job rather than a bathroom habit.
    * The closing vocative ", Grandma." addresses her
      directly and provides the single terminal full stop,
      keeping the one-sentence rule airtight.

Measurements of the winning text: 80 characters, well
inside the 200-character ceiling; 14 words, well inside
the 25-word ceiling; exactly one full stop, positioned
at the very end. The validate() helper below re-checks
every one of those facts, plus the no-jargon rule that
protects criterion 2, both before writing and again on
the bytes read back from disk.
"""

import os

# --- Gate constants (sealed RULES, mirrored from PREP.md) ---
MIN_CHARS = 1
MAX_CHARS = 200
MAX_WORDS = 25

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
GRANDMA_ADDRESS = ", Grandma."
PAYMENT_PHRASE = "Companies pay me"
PRODUCT_WORD = "soap"
AUDIENCE_PHRASE = "strangers watch"
FORBIDDEN_JARGON = (
    "influencer",
    "content",
    "brand",
    "followers",
    "viral",
)

ENTRY = (
    "Companies pay me to hold their soap near my face "
    "while strangers watch, Grandma."
)


def validate(text):
    """Check *text* against the gate and both judge criteria.

    Called once on the in-memory entry before any file is
    touched, and again on the decoded read-back bytes, so
    a corrupted write can never pass silently.
    """
    # Gate: length window and word ceiling.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert len(text.split()) <= MAX_WORDS, len(text.split())
    # Gate: a single line with no stray surrounding space.
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    # Gate: clean UTF-8 round-trip.
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: exactly one sentence, full stop at the end.
    assert text.count(".") == 1, text.count(".")
    assert text.endswith(GRANDMA_ADDRESS)
    assert "!" not in text and "?" not in text
    # Criterion 1: the job itself is stated, not hinted at.
    assert PAYMENT_PHRASE in text
    assert PRODUCT_WORD in text
    # Criterion 2: audience present, jargon absent, so that
    # Grandma pictures the scene with words she already owns.
    assert AUDIENCE_PHRASE in text
    assert "pay me" in text
    # Criterion 2, beat order: payment is named before the
    # soap-by-the-face gag, and the watching strangers close
    # the scene, so the laugh builds left to right.
    assert text.index(PAYMENT_PHRASE) < text.index(PRODUCT_WORD)
    assert text.index(PRODUCT_WORD) < text.index(AUDIENCE_PHRASE)
    assert text.index(AUDIENCE_PHRASE) < text.index(GRANDMA_ADDRESS)
    lowered = text.lower()
    for jargon in FORBIDDEN_JARGON:
        assert jargon not in lowered, jargon
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename.

    The temp-then-replace pattern means a crashed run can
    never leave a half-written entry.txt for the scorer.
    """
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
