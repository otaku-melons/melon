from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

from dublib.cli.messages.types import MessageType

if TYPE_CHECKING:
	from ..structs import ExecutableLine

@dataclass(frozen = True)
class ValidationMessage:
	"""Validation message."""

	line: "ExecutableLine"
	text: str
	type: Literal[MessageType.Error, MessageType.Warning] = MessageType.Error

@dataclass
class ValidationData:
	"""Validation process internal data."""

	is_options_ends: bool = False
	attributes: list[tuple["ExecutableLine", str]] = field(default_factory = list)
