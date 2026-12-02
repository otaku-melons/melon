from dataclasses import dataclass
from enum import Enum

from ...core.base.source_operator.enums import AttributeType

@dataclass(frozen = True)
class _DirectiveValidationData:
	"""Directive validation data."""

	values: tuple[str, ...] | None
	allow_list: bool
	allow_empty: bool

class Action(Enum):
	"""Attribute action."""

	DELETE = "delete"
	PURGE = "purge"

class Case(Enum):
	"""Letters case."""

	low = "low"
	up = "up"
	title = "title"

class Directive(Enum):
	"""Directive."""

	case = _DirectiveValidationData(("low", "title", "up"), False, False)
	delete = _DirectiveValidationData(None, False, True)
	drop = _DirectiveValidationData(None, True, True)
	type = _DirectiveValidationData((AttributeType.franchise.value, AttributeType.genre.value, AttributeType.person.value, AttributeType.tag.value), False, False)

class Flag(Enum):
	"""Script flag."""

	ignorecase = "ignorecase"
	purge = "purge"
