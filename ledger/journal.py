"""Append-only change log for a resource.

The journal is never rewritten. Each change adds a dated entry recording
what changed, why, how it was verified, and the rollback path. The next
agent session reads the tail of this file to understand recent history.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

_TEMPLATE = """\

## {when} — {what}

- **Why:** {why}
- **Verified:** {verified}
- **Rollback:** {rollback}
"""


def append_entry(
    resource_dir: str | Path,
    what: str,
    why: str,
    verified: str,
    rollback: str,
    when: str | None = None,
) -> Path:
    """Append a dated entry to a resource's ``JOURNAL.md``.

    Creates the journal with a header if it does not yet exist. The file
    is only ever appended to.

    Args:
        resource_dir: The resource directory (containing ``JOURNAL.md``).
        what: One-line description of the change.
        why: The reason for the change.
        verified: The observable signal that confirmed it worked.
        rollback: The path back to the prior state.
        when: ISO date string; defaults to today.

    Returns:
        The path to the journal file that was written.
    """
    resource_dir = Path(resource_dir)
    journal = resource_dir / "JOURNAL.md"
    when = when or date.today().isoformat()

    if not journal.exists():
        journal.write_text(f"# Journal — {resource_dir.name}\n\nAppend-only. Newest at the bottom.\n")

    entry = _TEMPLATE.format(when=when, what=what, why=why, verified=verified, rollback=rollback)
    with journal.open("a") as handle:
        handle.write(entry)
    return journal
