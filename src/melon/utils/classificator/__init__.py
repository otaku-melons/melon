from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from dublib.cli.messages.types import MessageType
from dublib.functions.data.dictionary import deep_merge

from ...core import exceptions
from ...core.base.formats.base_format.person import Person
from ...core.base.source_operator.enums import AttributeType
from .interpreter import Interpreter
from .interpreter.enums import Action
from .interpreter.structs import ClassifiedAttribute
from .parser import Parser
from .parser.enums import Flag
from .reader import Reader
from .structs import AttributesProcessingResult
from .validator import Validator
from .validator.structs import ValidationMessage

if TYPE_CHECKING:
	from collections.abc import Sequence

	from ...core.base.formats.base_format.data import BaseTitleData
	from .reader.structs import ExecutableLine

class Classificator:
	"""Attributes classificator."""

	def __init__(self, entry_point: Path):
		"""
		Attributes classificator.

		Args:
			entry_point (Path): Script entry point.
		"""

		self.__reader: Reader = Reader(entry_point)

		self.__parser: Parser = Parser()
		self.__interpreter: Interpreter = Interpreter(self.__reader, self.__parser)
		self.__validator: Validator = Validator()

		self.__flags: tuple[Flag, ...] = ()
		self.__operations: MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action] = MappingProxyType({})
		self.__operations_results: MappingProxyType[AttributeType, tuple[str, ...]] = MappingProxyType({})
		self.__lowercased_operations: MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action] = MappingProxyType({})

	def classify(self, attribute: str, attribute_type: AttributeType) -> tuple[ClassifiedAttribute, ...] | Action:
		"""
		Classify and mutate attribute

		Args:
			attribute (str): Attribute.
			attribute_type (AttributeType): Attribute type.

		Returns:
			tuple[ClassifiedAttribute, ...] | Action: Attribute operation.

		Raises:
			ClassificationError: Operation not found for attribute.
		"""

		if operation_results := self.__operations_results.get(attribute_type):
			if attribute in operation_results:
				return Action.OK

		if self.is_flag_activated(Flag.ignorecase):
			results: tuple[ClassifiedAttribute, ...] | Action | None = self.__lowercased_operations.get(attribute.lower())
		else:
			results: tuple[ClassifiedAttribute, ...] | Action | None = self.__operations.get(attribute)

		if not results:

			if self.is_flag_activated(Flag.purge):
				return Action.PURGE

			raise exceptions.utils.classificator.ClassificationError(f"Operation not found for attribute: \"{attribute}\".")

		return results

	def is_flag_activated(self, flag: Flag) -> bool:
		"""
		Check is flag activated.

		Args:
			flag (Flag): Script flag.

		Returns:
			bool: `True` if flag activated.
		"""

		return flag in self.__flags

	def load_operations(self) -> tuple["ValidationMessage", ...]:
		"""
		Load and validate operations from script.

		Returns:
			tuple[ValidationMessage, ...]: Validation messages. If not empty, operations loading failed.
		"""

		messages: tuple[ValidationMessage, ...] = self.__validator.validate(self.__reader)

		for message in messages:
			if message.type is MessageType.Error:
				return messages

		self.__flags = self.__parser.parse_flags(self.lines)
		self.__operations = self.__interpreter.build_operations()

		messages += self.__check_register()

		# TODO: Optimize.
		for message in messages:
			if message.type is MessageType.Error:
				return messages

		results_buffer: dict[AttributeType, list[str]] = {}
		for operation in self.__operations.values():

			if not isinstance(operation, tuple):
				continue

			for attribute_data in operation:
				results_buffer.setdefault(attribute_data.type, []).append(attribute_data.name)

		self.__operations_results = MappingProxyType({
			key: tuple(values)
			for key, values in results_buffer.items()
		})
		self.__lowercased_operations = MappingProxyType({
			key.lower(): value
			for key, value in self.__operations.items()
		}) if self.is_flag_activated(Flag.ignorecase) else MappingProxyType({})

		return ()

	def process_title(self, data: "BaseTitleData") -> AttributesProcessingResult:
		"""
		Process title genres and tags.

		Args:
			title (BaseTitleController[BaseTitleData]): Title controller.

		Returns:
			AttributesProcessingResult: Processing result
		"""

		attributes: dict[AttributeType, list[str]] = {}
		purged: list[str] = []
		not_found: list[str] = []

		deep_merge(attributes, self.__process_title_attributes(purged, not_found, data.genres, AttributeType.genre))
		deep_merge(attributes, self.__process_title_attributes(purged, not_found, data.tags, AttributeType.tag))

		data.set_genres(attributes.get(AttributeType.genre, ()))
		data.set_tags(attributes.get(AttributeType.tag, ()))
		data.set_franchises(attributes.get(AttributeType.franchise, ()))

		for person_name in attributes.get(AttributeType.person, ()):
			if not data.find_person(person_name):
				data.add_person(Person(person_name))

		return AttributesProcessingResult(tuple(purged), tuple(not_found))

	@property
	def entry_point(self) -> Path:
		"""Script entry point."""

		return self.__reader.entry_point

	@property
	def lines(self) -> tuple["ExecutableLine", ...]:
		"""Script executable lines."""

		return self.__reader.lines

	@property
	def register(self) -> "MappingProxyType[AttributeType, tuple[str, ...]] | None":
		"""Attributes register."""

		return self.__reader.register

	@property
	def sources(self) -> "MappingProxyType[AttributeType, tuple[str, ...]] | None":
		"""Attributes sources."""

		return self.__reader.sources

	def __check_register(self) -> tuple["ValidationMessage", ...]:
		"""
		Validate mutation operations with sources and register if available.

		Returns:
			tuple[ValidationMessage, ...]: Validation messages.
		"""

		errors: list[ValidationMessage] = []

		if self.register:
			for results in self.__operations.values():

				if not isinstance(results, tuple):
					continue

				for result in results:
					if result.name not in self.register[result.type]:
						errors.append(ValidationMessage(result.line, f"Mutation result {result.type.name.title()}({result.name}) missing in register."))

		return tuple(errors)

	def __process_title_attributes(self, purged: list[str], not_found: list[str], attributes: "Sequence[str]", attributes_type: AttributeType) -> dict[AttributeType, list[str]]:
		"""
		Process title attributes.

		Args:
			purged (list[str]): List to store purged attributes.
			not_found (list[str]): List to store not found attributes.
			attributes (Sequence[str]): Title attributes.
			attributes_type (AttributeType): Attribute type.

		Returns:
			dict[AttributeType, list[str]]: Processed attributes.
		"""

		results: dict[AttributeType, list[str]] = {}

		for attribute in attributes:

			try:
				action: tuple[ClassifiedAttribute, ...] | Action = self.classify(attribute, attributes_type)
			except exceptions.utils.classificator.ClassificationError:
				not_found.append(attribute)
				continue

			if not isinstance(action, tuple):

				if action is Action.PURGE:
					purged.append(attribute)

				if action is Action.OK:
					results.setdefault(attributes_type, []).append(attribute)

				continue

			for operation in action:
				results.setdefault(operation.type, []).append(operation.name)

		return results

	def __search_in_register(self, attribute_type: AttributeType, name: str | None) -> bool | None:
		"""
		Search attribute in register.

		Args:
			attribute_type (AttributeType): Attribute type.
			name (str | None): Attribute name.

		Returns:
			bool | None: `True` if found in register.

		Raises:
			MissingInRegisterError: Attribute mutation result missing in register.
		"""

		if not name or self.register is None:
			return

		if name not in self.register[attribute_type]:
			raise exceptions.utils.classificator.MissingInRegisterError(attribute_type, name)
