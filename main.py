#!/usr/bin/env python3
"""Write the one reply that ends any group-chat argument to
$OUTPUT_DIR/entry.txt.

Stage 2 (final): the tournament winner after its tightening pass --
"a second group chat" became "a smaller group chat", because the
thing everyone actually fears is the splinter chat where they get
discussed without the rest of the group. "Second" is merely
another chat; "smaller" is exclusion with an agenda. The repeated
"group chat ... group chat" was kept on purpose: the recursion is
the joke, and it needs no follow-up to explain itself. See
TOURNAMENT.md for the bracket and the revision table.

The threat is self-enforcing: typing again is what triggers the
punishment, so silence becomes the only safe move and the argument
ends itself. The entry is fixed text: no generator, no randomness,
no network. It is validated against the 1-280 character gate, then
written atomically (temp file in the same directory, chmod 0644
before the replace) so a reader never sees a partial entry.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "Next person to type gets added to a smaller group chat "
    "about this group chat."
)
MAX_CHARS = 280


def validate(entry: str) -> None:
    if not 1 <= len(entry) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(entry)}")
    if not entry.strip():
        raise ValueError("entry must not be only white space")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    entry.encode("utf-8")  # the gate requires UTF-8 text


def write_atomically(target: Path, text: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=target.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    validate(ENTRY)
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    write_atomically(output_dir / "entry.txt", ENTRY)


if __name__ == "__main__":
    main()
