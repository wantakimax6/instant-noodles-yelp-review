#!/usr/bin/env python3
"""Your Instant Noodles' One-Line Yelp Review of Your Life Choices.

A single pack of instant noodles reviews the person who boiled it at
2am instead of going to bed. The program writes exactly one line of at
most 199 characters to entry.txt in the grader's output directory.

Design notes (why this line, in a field of hundreds):
- The saturated angles in this bounty are the third packet this week,
  the unwashed mug, the 9am assignment and the seasoning packet torn
  with teeth, so this entry deliberately uses none of them.
- Instead it picks one specific, visual night: a birthday spent alone
  at 2am, where the noodle pack is forced to play every role at the
  party. The star rating and "party of one" keep the Yelp voice, the
  wish for sleep is the life-choice complaint, and the closing list
  (dessert, guest list, evidence) is the single payoff the setup
  earns rather than a pile of unrelated jokes.
"""

import os
import re
import sys
from pathlib import Path

# The entry: one Yelp-style line in the voice of the noodle pack.
# Two stars, because the owner showed up, but nobody else did.
REVIEW = (
    "★★☆☆☆ 2am on his birthday, party of one: he stuck a candle in me, "
    "sang quietly to himself, wished for sleep, then ate the cake — "
    "I was dessert, guest list, and evidence."
)

MIN_CHARS = 1
MAX_CHARS = 199  # hard gate from the competition rules
# A Yelp rating is exactly five star glyphs (filled or empty), then a space.
RATING_RE = re.compile(r"^[★☆]{5} ")
# Any run of two or more whitespace characters would look like padding.
EXCESS_WHITESPACE_RE = re.compile(r"\s{2,}")


def validate(line: str) -> str:
    """Check the line against every rule the sealed gate applies.

    The gate requires UTF-8 text of 1 to 199 characters that is not
    only whitespace. On top of that we require the things the judge's
    brief rewards, so a future edit cannot silently break the entry:
    a single line, a visible star rating, the 2am setting, and the
    noodle speaking in first person about its owner.
    """
    if not isinstance(line, str):
        raise TypeError("review must be text")
    # Reject padding instead of silently stripping it: the entry that
    # ships must be byte-identical to the reviewed constant above.
    if line != line.strip():
        raise ValueError("review must not have leading/trailing whitespace")
    cleaned = line
    if not cleaned:
        raise ValueError("review must not be empty or only whitespace")
    if "\n" in cleaned or "\r" in cleaned or "\t" in cleaned:
        raise ValueError("review must be exactly one line, no tabs")
    if EXCESS_WHITESPACE_RE.search(cleaned):
        raise ValueError("review must not contain excess whitespace")
    if not MIN_CHARS <= len(cleaned) <= MAX_CHARS:
        raise ValueError(
            f"review is {len(cleaned)} characters; "
            f"allowed range is {MIN_CHARS}-{MAX_CHARS}"
        )
    # The line must encode cleanly as UTF-8 (stars and dash included).
    cleaned.encode("utf-8")
    if not RATING_RE.match(cleaned):
        raise ValueError("review must open with a five-glyph star rating")
    if cleaned.count("★") + cleaned.count("☆") != 5:
        raise ValueError("rating must contain exactly five star glyphs")
    if "2am" not in cleaned:
        raise ValueError("review must keep the 2am setting")
    if " I was " not in cleaned:
        raise ValueError("the noodle pack must speak for itself")
    if not cleaned.endswith("."):
        raise ValueError("review must end with a full stop")
    return cleaned


def output_path() -> Path:
    """Resolve where entry.txt belongs, grader-style.

    The grader mounts the repository read-only and collects the entry
    from its output directory, so we never write next to this file.
    MAKEFUN_OUTPUT_DIR wins when set; otherwise the conventional
    /output directory is used.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(out_dir) / "entry.txt"


def main() -> int:
    try:
        line = validate(REVIEW)
    except (TypeError, ValueError) as exc:
        print(f"validation failed: {exc}", file=sys.stderr)
        return 1
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    # Write the single line with no trailing newline games: the gate
    # counts characters, and one clean line is the whole entry.
    path.write_text(line, encoding="utf-8")
    # Round-trip check: what landed on disk must be exactly the
    # validated line, byte for byte, or we fail loudly.
    written = path.read_bytes()
    if written != line.encode("utf-8"):
        print("output verification failed: bytes differ", file=sys.stderr)
        return 1
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
