from dataclasses import dataclass
from enum import Enum

from ....core.base.source_operator.enums import AttributeType

@dataclass(frozen = True)
class _DirectiveValidationData:
	"""Directive validation data."""

	values: tuple[str, ...] | None
	allow_list: bool
	allow_empty: bool

class Directive(Enum):
	"""Directive."""

	case = _DirectiveValidationData(("low", "title", "up"), False, False)
	delete = _DirectiveValidationData(None, False, True)
	drop = _DirectiveValidationData(None, True, True)
	type = _DirectiveValidationData((AttributeType.franchise.value, AttributeType.genre.value, AttributeType.person.value, AttributeType.tag.value), False, False)
