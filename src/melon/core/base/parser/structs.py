from dataclasses import dataclass

@dataclass(frozen = True)
class AmendResult:
	"""Amend result."""

	comment: str | None = None

@dataclass(frozen = True)
class Auto(AmendResult):
	"""Automatically detect amend status by chapter content."""

	pass

@dataclass(frozen = True)
class OK(AmendResult):
	"""Amendind successful."""

	pass

@dataclass(frozen = True)
class Skipped(AmendResult):
	"""
	Amending skipped.

	If `block_paid_chapters` enabled, amending of all other paid chapters will be skipped.
	"""

	block_paid_chapters: bool = True
