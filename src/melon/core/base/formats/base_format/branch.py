from abc import ABC
from collections.abc import Sequence
from typing import TYPE_CHECKING

from .....core import exceptions

if TYPE_CHECKING:
	from .chapter import BaseChapter

class Branch(ABC):
	"""Content branch."""

	def __init__(self, branch_id: int):
		"""
		Content branch.

		Args:
			branch_id (int): Branch ID.
		"""

		self.__id: int = branch_id
		self.__chapters: dict[int, BaseChapter] = {}

	def add_chapter(self, chapter: "BaseChapter"):
		"""
		Add chapter.

		Args:
			chapter (BaseChapter): Chapter.

		Returns:
			Description.
		"""

		if chapter.id in self.__chapters:
			raise exceptions.parsing.ParsingError(f"Chapters ID must be unique. {chapter.id} already in branch.")

		self.__chapters[chapter.id] = chapter

	def get_chapter_by_id(self, chapter_id: int) -> "BaseChapter | None":
		"""
		Get chapter by ID.

		Args:
			chapter_id (int): Chapter ID.

		Returns:
			BaseChapter | None: Chapter or `None` if not found.
		"""

		return self.__chapters.get(chapter_id)

	def has_chapter(self, chapter_id: int) -> bool:
		"""
		check is branch has chapter.

		Args:
			chapter_id (int): Chapter ID.

		Returns:
			bool: `True` if chapter in branch.
		"""

		return chapter_id in self.__chapters

	def remove_chapter(self, chapter_id: int) -> bool:
		"""
		Remove chapter.

		Args:
			chapter_id (int): Chapter ID.

		Returns:
			bool: `True` if chapter removed.
		"""

		if self.has_chapter(chapter_id):
			del self.__chapters[chapter_id]
			return True

		return False

	def replace_chapter(self, chapter: "BaseChapter", chapter_id: int):
		"""
		Replace chapter.

		Args:
			chapter (BaseChapter): Chapter.
			chapter_id (int): Chapter ID.

		Raises:
			ChapterNotFoundError: Chapter not found.
		"""

		if not self.has_chapter(chapter_id):
			raise exceptions.parsing.ChapterNotFoundError(chapter_id)

		self.__chapters[chapter_id] = chapter

	def reverse(self):
		"""Reverse chapter order."""

		self.__chapters = self._from_sequence(tuple(reversed(self.__chapters.values())))

	def sort(self):
		"""Sort chapters by numbering."""

		self.__chapters = self._from_sequence(sorted(
			self.chapters,
			key = lambda chapter: (
				float(chapter.volume or 0),
				float(chapter.number or 0),
			),
		))

	def to_tuple(self) -> tuple[dict, ...]:
		"""Get dictionary representations of chapters."""

		return tuple(chapter.to_dict() for chapter in self.chapters)

	@property
	def chapters(self) -> tuple["BaseChapter", ...]:
		"""Chapters."""

		return tuple(self.__chapters.values())

	@property
	def chapters_count(self) -> int:
		"""Chapters count."""

		return len(self.__chapters.values())

	@property
	def empty_chapters_count(self) -> int:
		"""E,pty chapters count."""

		return sum(1 for chapter in self.__chapters.values() if chapter.is_empty)

	@property
	def id(self) -> int:
		"""Branch ID."""

		return self.__id

	def _from_sequence(self, chapters: Sequence["BaseChapter"]) -> dict[int, "BaseChapter"]:
		"""
		Make dictionary from branches sequence.

		Args:
			chapters (Sequence[BaseChapter]): Chapters.

		Returns:
			dict[int, BaseChapter]: Dictionary in which key is chapter ID and value is chapter.
		"""

		return {CurrentChapter.id: CurrentChapter for CurrentChapter in chapters}
