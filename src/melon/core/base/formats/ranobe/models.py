from typing import Annotated, Literal

from dublib.validators import types

from ..base_format.models import BaseChapterModel, BaseTitleModel
from .enums import ChapterType

class RanobeChapterModel(BaseChapterModel):
	"""Ranobe chapter model."""

	type: ChapterType | None
	paragraphs: list[str]
	footnotes: dict[str, list[str]]

class RanobeModel(BaseTitleModel[RanobeChapterModel]):
	"""Ranobe model."""

	format: Literal["melon-ranobe"]
	original_language: Annotated[str, types.LanguageCode] | None
