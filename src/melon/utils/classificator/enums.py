from enum import Enum

class Action(Enum):
	"""Attribute action."""

	DELETE = "delete"

class AttributeType(Enum):
	"""Classificator type."""

	franchise = "franchises"
	genre = "genres"
	person = "persons"
	tag = "tags"

class Case(Enum):
	"""Letters case."""

	low = "low"
	up = "up"
	title = "title"

class Flag(Enum):
	"""Script flag."""

	ignorecase = "ignorecase"
	purge = "purge"
	register = "register"
	sources = "sources"
