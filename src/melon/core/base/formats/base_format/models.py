from typing import Annotated, Literal

from pydantic import AnyHttpUrl, BaseModel, Field

from dublib.validators import types

from .enums import Status

class BaseChapterModel(BaseModel):
	"""Base chapter model."""

	id: int
	slug: str | None
	volume: float | int | None
	number: float | int | None
	name: str | None
	is_paid: bool | None
	workers: list[str]

class BranchInfoModel(BaseModel):
	"""Branch info model."""

	id: int
	chapters_count: int

class ImageModel(BaseModel):
	"""Image model."""

	link: AnyHttpUrl
	file: str | None
	width: int | None = None
	height: int | None = None

class PersonModel(BaseModel):
	"""Person model."""

	name: str
	another_names: list[str]
	images: list[ImageModel]
	description: list[str]

class BaseTitleModel[C: "BaseChapterModel"](BaseModel):
	"""Base title model."""

	format: Literal["melon-manga", "melon-ranobe"] = Field(frozen = True)
	domain: Annotated[str, types.Domain]
	id: int
	slug: str
	localized_name: str | None
	eng_name: str | None
	another_names: list[str]
	covers: list[ImageModel]
	authors: list[str]
	publication_year: int | None
	description: list[str]
	age_limit: int | None
	status: Status | None
	is_licensed: bool | None
	genres: list[str]
	tags: list[str]
	franchises: list[str]
	persons: list[PersonModel]
	branches: list[BranchInfoModel]
	content: dict[int, list[C]]
