"""The CapitalWorld game: one player in the virtual economy. Virtual money only; it never imports the finance app."""
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent / "research_prototype"
if str(ENGINE) not in sys.path:
    sys.path.insert(0, str(ENGINE))


class UserError(Exception):
    """A plain sentence for the player."""

    def __init__(self, text, status=400):
        super().__init__(text)
        self.status = status
