#!/usr/bin/env python3
"""Grandma-job entry v3: explain a modern job in one sentence.

Competition shape (sealed gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8, between 1 and 200 characters.
    * It must be exactly one sentence, at most 25 words long.
    * The sentence explains a modern job so that a grandmother
      both understands the work and laughs at the picture.

Round-1 debrief (our soap-face entry scored 328981,
rank 3929 of 4150):
    * The entries ranked 51-100 all share one mechanism:
      "Grandma, I'm a <real job title>: <one vivid analogy
      built from Grandma's own world>" - a robot cook told
      not to butter the cat, masking tape over a TV remote's
      buttons, a parrot scolded for inventing a casserole
      recipe, burglars who pretend to be grandchildren.
    * Our v1 named no job at all. "Companies pay me to hold
      their soap near my face while strangers watch" asks
      the judge to infer "influencer" from a still-life gag,
      and the scene has no Grandma-world anchor: no cat, no
      kitchen, no village, nothing she can point at. Every
      neighbour at ranks 3924-3934 is the same failure mode:
      a vague title or an abstract shelf-in-the-sky image.
    * Fix: name the job in the first clause, then explain
      its function with props from her world, in one beat.

Candidate adjudication for v3:
    * Content-moderator draft: "Grandma, I'm a content
      moderator: I tear the rude notes off the village
      noticeboard all day before the grandchildren can
      read them." The job is named and the noticeboard is
      a real Grandma-world prop, so clarity is strong.
      But the beat is protective rather than funny: she
      nods, she does not laugh. Criterion 2 trails.
    * UX-designer draft: "Grandma, I'm a UX designer: I
      move the handle on doors everyone pushes, so nobody
      has to feel silly for pulling." The door gag is
      visual, yet "UX" is unexplained jargon and the
      handle mechanics wobble: handles do not move on
      push doors, so the picture needs a footnote.
    * SEO draft, the winner: "Grandma, I'm an SEO
      specialist: I rearrange the village shop signs so
      the bakery shows up before the barber when strangers
      ask for bread." The job is named outright, matching
      the winning mechanism. Its function - deciding
      which result a searcher sees first - is mapped onto
      shop signs on a village street, props she has read
      all her life. The laugh is the mild absurdity of a
      grown person shuffling signs so bread outranks
      haircuts, and the ranking idea lands without the
      words "search", "engine" or "algorithm" ever
      appearing. It also avoids the crowded AI-trainer
      cluster that fills the 51-100 samples.

Why the winner's wording is locked:
    * "Grandma, I'm an SEO specialist:" follows the
      51-100 mechanism exactly: address her, name the
      job, then explain by analogy after the colon.
    * "rearrange the village shop signs" turns ranking
      into a physical act she can mime.
    * "the bakery shows up before the barber" states the
      ordering outcome with two shops she can picture,
      and "when strangers ask for bread" supplies the
      searcher whose question starts the whole job.
    * One full stop, at the very end; the colon carries
      the title-to-analogy hinge without splitting the
      sentence.

Measurements of the winning text: 24 words, inside the
25-word ceiling; under 200 characters; exactly one full
stop, positioned at the very end. The validate() helper
below re-checks every one of those facts, plus the
mechanism locks (job named, Grandma-world props present,
search-engine jargon absent), both before writing and
again on the bytes read back from disk.
"""

import os

# --- Gate constants (sealed RULES) ---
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
OPENING_ADDRESS = "Grandma, "
JOB_PHRASE = "I'm an SEO specialist"
HINGE = ": "
ACTION_PHRASE = "rearrange the village shop signs"
ORDER_PHRASE = "the bakery shows up before the barber"
SEARCHER_PHRASE = "when strangers ask for bread"
GRANDMA_WORLD_PROPS = ("village", "bakery", "barber", "bread")
FORBIDDEN_JARGON = (
    "search engine",
    "algorithm",
    "google",
    "keyword",
    "ranking",
    "website",
    "internet",
)

ENTRY = (
    "Grandma, I'm an SEO specialist: I rearrange the "
    "village shop signs so the bakery shows up before "
    "the barber when strangers ask for bread."
)


def validate(text):
    """Check *text* against the gate and the r1 mechanism.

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
    # Gate: no doubled spaces anywhere, so the spoken
    # rhythm the judge reads is the rhythm we locked.
    assert "  " not in text
    # Mechanism: the job title is named exactly once;
    # repeating it would spend words the analogy needs.
    assert text.count("SEO specialist") == 1
    # Mechanism: the two shops stay distinct and in
    # bakery-first order, which is the ranking outcome.
    assert text.index("bakery") < text.index("barber")
    # Gate: clean UTF-8 round-trip.
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Gate: exactly one sentence, full stop at the end.
    assert text.count(".") == 1, text.count(".")
    assert text.endswith(".")
    assert "!" not in text and "?" not in text
    # Mechanism: address her first, name the job, then
    # explain by analogy after a single colon hinge.
    assert text.startswith(OPENING_ADDRESS)
    assert JOB_PHRASE in text
    assert text.count(HINGE) == 1, text.count(HINGE)
    assert text.index(JOB_PHRASE) < text.index(HINGE)
    assert text.index(HINGE) < text.index(ACTION_PHRASE)
    # Mechanism: the analogy states an ordering outcome
    # and ends on the searcher's question.
    assert ORDER_PHRASE in text
    assert SEARCHER_PHRASE in text
    assert text.index(ACTION_PHRASE) < text.index(ORDER_PHRASE)
    assert text.index(ORDER_PHRASE) < text.index(SEARCHER_PHRASE)
    # Mechanism: every Grandma-world prop is present and
    # no search-engine jargon leaks into her picture.
    lowered = text.lower()
    for prop in GRANDMA_WORLD_PROPS:
        assert prop in lowered, prop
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
