from dataclasses import dataclass

@dataclass(frozen = True)
class AttributesProcessingResult:
	"""Attributes processing result."""

	purged: tuple[str, ...]
	not_found: tuple[str, ...]
