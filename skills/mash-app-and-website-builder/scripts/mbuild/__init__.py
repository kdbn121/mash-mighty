"""MASH App and Website Builder. MIT, MASHWOOD CREATIONS."""
from pathlib import Path

__version__ = "1.0.0"
SKILL = Path(__file__).resolve().parent.parent.parent
KITS = SKILL / "kits"


class Stop(SystemExit):
    """A mistake the person can fix. The message says how."""
