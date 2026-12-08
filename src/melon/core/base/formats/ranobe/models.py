from typing import Literal

from ..base_format.models import BaseChapterModel, BaseTitleModel

class RanobeChapterModel(BaseChapterModel):
	"""Ranobe chapter model."""

	paragrsphs: list[str]
	footnotes: dict[str, list[str]]

class MangaModel[C: RanobeChapterModel](BaseTitleModel):
	"""Ranobe model."""

	format: Literal["melon-ranobe"]
