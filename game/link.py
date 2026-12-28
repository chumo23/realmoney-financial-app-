"""The game's end of the one-way link. It only reads, and only the inbox that the finance app fills.

The inbox exists only after the owner has turned sharing on in the finance app's settings.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "real_inbox").exists() and (ROOT / "finance-app" / "real_inbox").exists():
    sys.path.insert(0, str(ROOT / "finance-app"))       # the shared files keep it there

try:
    from real_inbox import InboxError, read, windows_inbox, windows_key
except ImportError:                                     # the game also runs without the link
    read = None

    class InboxError(Exception):
        pass


def shared(after):
    """The copies that the owner chose to share."""
    if read is None:
        raise InboxError("the link is not installed")
    return read(windows_inbox(), windows_key(), after)


def practice(folder):
    """A reader for the made-up records of `python -m finance --demo --link-folder FOLDER`."""
    folder = Path(folder)

    def inbox(after):
        if read is None:
            raise InboxError("the link is not installed")
        try:
            key = (folder / "practice-key.txt").read_text(encoding="utf-8").strip()
        except OSError:
            raise InboxError("nothing is shared yet") from None
        return read(folder / "inbox.db", key, after)
    return inbox
