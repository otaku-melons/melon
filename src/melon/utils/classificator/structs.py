from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from ...core.base.source_operator.enums import AttributeType
	from .enums import Case

@dataclass(frozen = True)
class ClassifiedAttribute:
	"""Classified attribute."""

	name: str
	type: "AttributeType"

@dataclass(frozen = True)
class DirectiveData:
	"""Directive data."""

	name: str
	values: tuple[str, ...] = ()

@dataclass(frozen = True)
class ExecutableLine:
	"""Script executable line."""

	module: str
	is_entry_point: bool

	number: int
	value: str

@dataclass(frozen = True)
class MutatorData:
	"""Attribute mutator data."""

	value: str
	results: MappingProxyType["AttributeType | None", tuple[str, ...]] = MappingProxyType({})

@dataclass
class WorkData:
	"""Script parsing process data."""

	current_type: "AttributeType | None" = None
	current_case: "Case | None" = None
	is_delete: bool = False
