from typing import Literal

from ..base_format.models import BaseChapterModel, BaseTitleModel
from .enums import ChapterType

class RanobeChapterModel(BaseChapterModel):
	"""Ranobe chapter model."""

	type: ChapterType | None
	paragrsphs: list[str]
	footnotes: dict[str, list[str]]

class RanobeModel[C: RanobeChapterModel](BaseTitleModel):
	"""Ranobe model."""

	format: Literal["melon-ranobe"]
