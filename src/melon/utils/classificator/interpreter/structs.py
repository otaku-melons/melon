from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from ....core.base.source_operator.enums import AttributeType
	from ..reader.structs import ExecutableLine
	from .enums import Case

@dataclass(frozen = True)
class ClassifiedAttribute:
	"""Classified attribute."""

	name: str
	type: "AttributeType"
	line: "ExecutableLine"

@dataclass
class WorkData:
	"""Script parsing process data."""

	current_type: "AttributeType | None" = None
	current_case: "Case | None" = None
	is_delete: bool = False
