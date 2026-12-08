from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from ....core.base.source_operator.enums import AttributeType

@dataclass(frozen = True)
class DirectiveData:
	"""Directive data."""

	name: str
	values: tuple[str, ...] = ()

@dataclass(frozen = True)
class MutatorData:
	"""Attribute mutator data."""

	value: str
	results: MappingProxyType["AttributeType | None", tuple[str, ...]] = MappingProxyType({})

