from types import MappingProxyType
from typing import TYPE_CHECKING

from ....core import exceptions
from ....core.base.source_operator.enums import AttributeType
from .enums import Action, Case
from .structs import ClassifiedAttribute, WorkData

if TYPE_CHECKING:
	from ..parser import Parser
	from ..parser.structs import DirectiveData
	from ..reader import Reader
	from ..reader.structs import ExecutableLine

class Interpreter:
	"""Script interpreter."""

	def __init__(self, reader: "Reader", parser: "Parser"):
		"""
		Script interpreter.

		Args:
			reader (Reader): Script reader.
			parser (Parser): Script parser.
		"""

		self.__reader: Reader = reader
		self.__parser: Parser = parser

	def build_operations(self) -> MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action]:  # noqa: C901
		"""
		Build attributes operations.

		Returns:
			MappingProxyType[str, tuple[ClassifiedAttribute, ...]]: Attributes operations.

		Raises:
			ClassificationError: Mutation redefined.
			UntypedAttributeError: Attribute untyped.
		"""

		work_data: WorkData = WorkData()
		operations: dict[str, tuple[ClassifiedAttribute, ...] | Action] = {}

		for line in self.reader.lines:

			# TODO: Cut options from script lines.
			if line.value.startswith("!"):
				continue

			if line.value.startswith("@"):
				self.__execute_directive(line, work_data)
				continue

			mutator = self.parser.parse_mutator(line)
			if mutator.value in operations:
				raise exceptions.utils.classificator.ClassificationError(f"Mutation redefined: \"{mutator.value}\".")

			if work_data.is_delete:
				operations[mutator.value] = Action.DELETE
				continue

			if not mutator.results:

				if not work_data.current_type:
					raise exceptions.utils.classificator.UntypedAttributeError(mutator.value)

				name: str = self.__case_value(mutator.value, work_data)
				operations[mutator.value] = (ClassifiedAttribute(
					name = name,
					type = work_data.current_type,
					line = line,
				),)

			buffer: list[ClassifiedAttribute] = []
			for attribute_type, results in mutator.results.items():
				attribute_type = attribute_type or work_data.current_type

				if attribute_type is None:
					raise exceptions.utils.classificator.UntypedAttributeError(mutator.value)

				for result in results:
					buffer.append(ClassifiedAttribute(
						name = result,
						type = attribute_type,
						line = line,
					))
				operations[mutator.value] = tuple(buffer)

		return MappingProxyType(operations)

	@property
	def parser(self) -> "Parser":
		"""Script parser."""

		return self.__parser

	@property
	def reader(self) -> "Reader":
		"""Script reader."""

		return self.__reader

	def __case_value(self, value: str, work_data: WorkData) -> str:
		"""
		Transform operation value case.

		Args:
			value (str): Operation value.
			work_data (WorkData): Script parsing process data.

		Returns:
			str: Operation cased result.
		"""

		match work_data.current_case:
			case Case.low: return value.lower()
			case Case.title: return value.title()
			case Case.up: return value.upper()

		return value

	def __execute_directive(self, line: "ExecutableLine", work_data: WorkData):
		"""
		Execute directive.

		Args:
			line (ExecutableLine): Script executable line.
			work_data (WorkData): Script parsing process data.
		"""

		directive: DirectiveData | None = self.parser.parse_directive(line)

		if not directive:
			return

		match directive.name:

			case "case":
				value: str = directive.values[0]
				work_data.current_case = Case(value)

			case "delete":
				work_data.is_delete = True

			case "drop":
				values = directive.values or ("case", "delete", "drop")

				for value in values:
					match value:
						case "type": work_data.current_type = None
						case "case": work_data.current_case = None
						case "delete": work_data.is_delete = False

			case "type":
				value: str = directive.values[0]
				work_data.current_type = AttributeType(value)

	def __get_attribute_type_by_first_letter(self, letter: str) -> AttributeType:
		"""
		Get attribute type by first letter.

		Args:
			letter (str): Letter.

		Returns:
			AttributeType: Description.

		Raises:
			ClassificationError: Unknown attribute type cut.
			ValueError: Only letter can be accepted, not string.
		"""

		if len(letter) > 1:
			raise ValueError("Only letter can be accepted, not string.")

		for attribute_type in AttributeType:
			if attribute_type.value.startswith(letter):
				return attribute_type

		raise exceptions.utils.classificator.ClassificationError(f"Unknown attribute type cut: \"{letter}\".")
