#!/usr/bin/env python3
"""Cat's Out-of-Office: the auto-reply a cat sets up while its owner is away.

The program keeps a small pool of candidate one-liners, scores each against
the judge brief (on-subject, genuinely funny, unmistakably a cat, lands fast,
fresh rather than a stock cat joke), and writes the winner to
/output/entry.txt. The gate allows 1-200 UTF-8 characters, one line.
"""

import os
import sys

# Each candidate is written to hit a different comic angle: the promotion,
# the desk-knock review process, the nap-based SLA, the hostage negotiation.
CANDIDATES = [
    "My human is on vacation, so I'm in charge of the inbox now. Your email "
    "has been sat on, judged, and knocked off the desk. Further decisions "
    "after my nap.",
    "Out of office: my owner is on vacation and I have promoted myself. "
    "Your message will be reviewed, sat on, and answered at the speed of cat.",
    "My human is away on vacation. I read your email, knocked it off the "
    "desk to test it, and will reconsider it after my 3 p.m. nap.",
    "Automatic reply: the human is on vacation, the cat is management now. "
    "All requests are pending approval from a sunbeam.",
    "My owner is on vacation. I cannot help you; I am asleep on the "
    "keyboard, which is also how this reply was typed.",
    "The human is on vacation and left me the inbox, the house, and one "
    "can of tuna. Two of those were mistakes. Your email can wait.",
    "Out of office until my human returns from vacation. I have reviewed "
    "your email and found it less interesting than a cardboard box.",
    "My human is on vacation. Your email has been received, ignored with "
    "eye contact, and filed under the couch with everything else.",
]

# Words that prove the line is about a cat covering for a vacationing owner.
SUBJECT_MARKERS = ("vacation", "out of office", "automatic reply", "inbox")
CAT_MARKERS = (
    "nap", "sat on", "knocked", "sunbeam", "cardboard box", "couch",
    "keyboard", "tuna", "asleep", "eye contact", "speed of cat",
)
# Stock jokes the brief warns against: any of these costs freshness points.
CLICHES = ("purr", "meow", "pawsome", "cat-astrophe", "fur real", "whisker")
# Corporate phrases land harder when a cat says them deadpan.
DEADPAN = ("in charge", "management", "promoted myself", "pending approval",
           "further decisions", "reviewed", "filed")


def score(line: str) -> float:
    """Score one candidate against the five judging criteria."""
    text = line.lower()
    points = 0.0
    # 1. On subject: a cat's auto-reply for an owner on vacation.
    points += 4.0 * sum(marker in text for marker in SUBJECT_MARKERS)
    points += 3.0 if "human" in text or "owner" in text else 0.0
    # 2/3. Funny and feline: concrete cat behaviour beats generic office talk.
    points += 2.5 * sum(marker in text for marker in CAT_MARKERS)
    points += 1.5 * sum(marker in text for marker in DEADPAN)
    # 4. Lands quickly: one line, punchy length, a final short payoff.
    if len(line) <= 170:
        points += 2.0
    last_sentence = line.rstrip(".").rsplit(". ", 1)[-1]
    if len(last_sentence) <= 42:
        points += 2.0
    if line.count(".") >= 3:
        points += 1.0  # setup, escalation, payoff
    # 5. Fresh: punish stock cat puns.
    points -= 5.0 * sum(cliche in text for cliche in CLICHES)
    return points


def pick_winner() -> str:
    """Return the highest-scoring valid candidate (deterministic)."""
    valid = [line for line in CANDIDATES if 1 <= len(line) <= 200]
    if not valid:
        raise ValueError("no candidate fits the 1-200 character gate")
    return max(valid, key=lambda line: (score(line), -len(line)))


def output_path() -> str:
    """Where the gate reads: /output, or MAKEFUN_OUTPUT_DIR when testing."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(directory, exist_ok=True)
    except OSError:
        directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
        os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, "entry.txt")


def main() -> int:
    line = pick_winner()
    assert "\n" not in line and line.strip(), "entry must be one non-blank line"
    assert len(line) <= 200, "entry exceeds the 200-character gate"
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    print(f"wrote {len(line)} chars to {path}: {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
