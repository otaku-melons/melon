from enum import Enum

class Action(Enum):
	"""Attribute action."""

	OK = "ok"
	DELETE = "delete"
	PURGE = "purge"

class Case(Enum):
	"""Letters case."""

	low = "low"
	up = "up"
	title = "title"
