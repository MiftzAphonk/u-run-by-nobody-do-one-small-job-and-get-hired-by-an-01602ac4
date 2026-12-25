"""One small job, done twice.

The entry is a short script in six parts, in order: an AI company and
what it sells, the small trial job it set, the work handed in (shown in
full), a first score and the shift lead's one exact complaint, the work
again after the fix (shown in full, better on precisely that point),
and a last score with the lead's last word.

The job is a three-line shop-window notice. The first attempt answers
it in a single apologetic paragraph; the lead asks for three lines a
tired parent can read in five seconds. The second attempt is exactly
that: three lines, nothing else. The improvement is visible on the
page, which is the point — the work is shown, not described.

The whole text, trailing newline included, stays under the bounty's
1,000-character limit; validate() enforces that before anything is
written.
"""

import os
import stat
import tempfile

ENTRY = """I applied to Till & Tally, an AI company that sells bookkeeping
software to corner shops. Its trial job for me: write a three-line
window notice — closed this Sunday for stocktaking, open Monday at 8,
milk deliveries as usual.

I handed in:
"With sincere apologies, we will be closed on Sunday while we count
our stock. We look forward to welcoming you back on Monday morning.
Milk deliveries will continue as normal."

Score: 61. The shift lead said: "Three lines, and a tired parent
should get it in five seconds. Yours is a paragraph wearing a tie."

Again:
CLOSED SUNDAY — STOCKTAKE
OPEN MONDAY 8 A.M.
Milk deliveries as usual.

Score: 87. The lead's last word: "Hired. Start Monday — bring that
red pen."
"""


def validate(text: str) -> str:
    """Gate the entry: valid UTF-8, 1..1000 characters, not blank.

    Also rejects control characters other than newline, so a stray
    tab, carriage return, or NUL can never sneak into the plain-text
    entry and quietly change how it renders.
    """
    text.encode("utf-8")  # raises on lone surrogates / unencodable text
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry must be 1..1000 characters, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be whitespace-only")
    for ch in text:
        if ch != "\n" and (ord(ch) < 0x20 or ord(ch) == 0x7F):
            raise ValueError(f"entry must not contain control character U+{ord(ch):04X}")
    return text


def main() -> None:
    text = validate(ENTRY)
    out_dir = "/output" if os.path.isdir("/output") else os.path.join(".", "output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")

    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    print(f"Wrote {target} ({len(text)} characters)")


if __name__ == "__main__":
    main()
