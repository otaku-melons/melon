from dataclasses import dataclass

from ...core.base.formats.ranobe.enums import ChapterType

@dataclass(frozen = True)
class HeaderData:
	"""Chapter header data."""

	volume: float | int | None
	number: float | int | None
	name: str | None
	chapter_type: ChapterType | None

	def __bool__(self) -> bool:
		"""
		Interpret data into boolean value.

		Returns:
			bool: `True` if parsed number.
		"""

		return bool(self.number)
