from typing import Literal

from ..base_format.models import BaseChapterModel, BaseTitleModel, ImageModel
from .enums import Type

class MangaChapterModel(BaseChapterModel):
	"""Manga chapter model."""

	slides: list[ImageModel]

class MangaModel[C: MangaChapterModel](BaseTitleModel):
	"""Manga model."""

	format: Literal["melon-manga"]
	type: Type | None
