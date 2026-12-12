from itertools import chain
from typing import TYPE_CHECKING

from dublib.cli.messages.types import MessageType

from ....core.exceptions.utils.classificator import ClassificationError
from ..parser import Parser
from ..parser.enums import Flag
from ..validator.enums import Directive
from .structs import MutationRawData, ValidationData, ValidationMessage

if TYPE_CHECKING:
	from ..reader import Reader
	from ..reader.structs import ExecutableLine

class Validator:
	"""Script validator."""

	def __init__(self):
		"""Script validator."""

		self.__parser: Parser = Parser()

	def validate(self, reader: "Reader") -> tuple[ValidationMessage, ...]:
		"""
		Validate script.

		Args:
			reader (Reader): Script reader.

		Returns:
			tuple[ValidationMessage, ...]: Validation messages.
		"""

		messages: list[ValidationMessage] = []
		data: ValidationData = ValidationData()

		for line in reader.lines:
			first_character: str = line.value[0]

			match first_character:

				case "!":
					messages += self.__validate_flag(line, data)

				case "@":
					data.is_options_ends = True
					messages += self.__validate_directive(line)

				case _:
					data.is_options_ends = True
					messages += self.__validate_mutator(line, data)

		messages += self.__check_sources(reader, data)

		return tuple(messages)

	@property
	def parser(self) -> Parser:
		"""Script parser."""

		return self.__parser

	def __check_sources(self, reader: "Reader", data: ValidationData) -> tuple[ValidationMessage, ...]:
		"""
		Check attributes sources.

		Args:
			reader (Reader): Script reader.
			data (ValidationData): Validation process internal data.

		Returns:
			tuple[ValidationMessage, ...]: Validation messages.
		"""

		if reader.sources is None or not data.mutations_raw_results:
			return ()

		messages: list[ValidationMessage] = []
		sources: tuple[str, ...] = tuple(chain.from_iterable(reader.sources.values()))

		for value, mutation_raw_data in data.mutations_raw_results.items():
			if value not in sources:
				messages.append(ValidationMessage(mutation_raw_data.line, f"Attribute not found in sources: \"{value}\".", type = MessageType.Warning))

		return tuple(messages)

	def __validate_directive(self, line: "ExecutableLine") -> tuple[ValidationMessage, ...]:  # noqa: C901
		"""
		Validate directive.

		Args:
			line (ExecutableLine): Script executable line.

		Returns:
			tuple[ValidationMessage, ...]: Validation messages.
		"""

		messages: list[ValidationMessage] = []

		if "[" in line.value and not line.value.endswith("]"):
			messages.append(ValidationMessage(line, "Unclosed square bracket.", type = MessageType.Warning))

		if line.value.endswith("]") and "[" not in line.value:
			messages.append(ValidationMessage(line, "Unopened square bracket."))

		name: str = line.value.split("[", maxsplit = 1)[0].lstrip("@")
		if name != name.strip():
			messages.append(ValidationMessage(line, "Extra space between directive name and values.", type = MessageType.Warning))

		directive_data = self.parser.parse_directive(line)

		if directive_data is None:
			messages.append(ValidationMessage(line, "Unparsable directive."))
			return tuple(messages)

		try:
			directive = Directive[directive_data.name]
		except ValueError:
			messages.append(ValidationMessage(line, f"Unknown directive: \"@{directive_data.name}\"."))
			return tuple(messages)

		if directive.value.values:

			if len(directive_data.values) > 1 and not directive.value.allow_list:
				messages.append(ValidationMessage(line, "Multiple values denied."))

			if not directive_data.values and not directive.value.allow_empty:
				messages.append(ValidationMessage(line, "Value for directive required."))

			else:
				for value in directive_data.values:
					if value not in directive.value.values:
						messages.append(ValidationMessage(line, f"Unknown directive value: \"{value}\"."))

		return tuple(messages)

	def __validate_flag(self, line: "ExecutableLine", data: ValidationData) -> tuple[ValidationMessage, ...]:
		"""
		Validate flag.

		Args:
			line (ExecutableLine): Script executable line.
			data (ValidationData): Validation process internal data.

		Returns:
			tuple[ValidationMessage, ...]: Validation messages.
		"""

		messages: list[ValidationMessage] = []

		if data.is_options_ends:
			messages.append(ValidationMessage(line, "Option isn't on script entry point top."))

		flag: str = line.value[1:]

		try:
			Flag(flag)
		except ValueError:
			messages.append(ValidationMessage(line, f"Unknown flag: \"!{flag}\"."))

		return tuple(messages)

	def __validate_mutator(self, line: "ExecutableLine", data: ValidationData) -> tuple[ValidationMessage, ...]:
		"""
		Validate mutator.

		Args:
			line (ExecutableLine): Script executable line.

		Returns:
			tuple[ValidationMessage, ...]: Validation messages.
		"""

		try:
			mutator_data = self.parser.parse_mutator(line)
		except ClassificationError as exception:
			return (ValidationMessage(line, str(exception)),)

		messages: list[ValidationMessage] = []

		if mutator_data.value in data.mutations_raw_results:
			messages.append(ValidationMessage(line, f"Mutation redefined for attribute: \"{mutator_data.value}\"."))

		data.mutations_raw_results[mutator_data.value] = MutationRawData(
			line = line,
			value = mutator_data.value,
			results = tuple(chain.from_iterable(mutator_data.results.values())),
		)

		return tuple(messages)
