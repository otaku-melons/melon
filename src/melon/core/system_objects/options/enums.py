from enum import Enum
from pathlib import Path

class DefaultDirectory(Enum):
	"""Default directory."""

	CONFIGS = Path("configs")
	TEMP = Path("temp")
	OUTPUT = Path("output")
