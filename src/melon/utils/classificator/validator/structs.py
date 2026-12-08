from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

from dublib.cli.messages.types import MessageType

if TYPE_CHECKING:
	from ..reader.structs import ExecutableLine

@dataclass(frozen = True)
class ValidationMessage:
	"""Validation message."""

	line: "ExecutableLine"
	text: str
	type: Literal[MessageType.Error, MessageType.Warning] = MessageType.Error

@dataclass(frozen = True)
class MutationRawData:
	"""Mutation raw data."""

	line: "ExecutableLine"
	value: str
	results: tuple[str, ...]

@dataclass
class ValidationData:
	"""Validation process internal data."""

	is_options_ends: bool = False
	mutations_raw_results: dict[str, MutationRawData] = field(default_factory = dict)
