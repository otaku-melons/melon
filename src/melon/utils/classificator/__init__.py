from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from dublib.functions.data.dictionary import deep_merge

from ...core import exceptions
from ...core.base.formats.base_format.person import Person
from ...core.base.source_operator.enums import AttributeType
from .interpreter import Interpreter
from .interpreter.enums import Action
from .interpreter.structs import ClassifiedAttribute
from .parser import Parser
from .parser.enums import Flag
from .validator import Validator
from .validator.structs import ValidationMessage

if TYPE_CHECKING:
	from collections.abc import Sequence

	from ...core.base.formats.base_format.data import BaseTitleData
	from .reader import Reader
	from .reader.structs import ExecutableLine

class Classificator:
	"""Attributes classificator."""

	def __init__(self, reader: "Reader"):
		"""
		Attributes classificator.

		Args:
			entry_point (PathLike[str] | str): Script entry point.
		"""

		self.__reader: Reader = reader

		self.__parser: Parser = Parser()
		self.__interpreter: Interpreter = Interpreter(self.__reader, self.__parser)
		self.__validator: Validator = Validator()

		self.__flags: tuple[Flag, ...] = ()
		self.__operations: MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action] = MappingProxyType({})
		self.__lowercased_operations: MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action] = MappingProxyType({})

	def classify(self, attribute: str) -> tuple[ClassifiedAttribute, ...] | Action:
		"""
		Classify and mutate attribute

		Args:
			attribute (str): Attribute.

		Returns:
			tuple[ClassifiedAttribute, ...] | Action: Attribute operation.

		Raises:
			ClassificationError: Operation not found for attribute.
			MissingInSourcesError: Attribute missing in sources.
		"""

		if self.sources is not None:
			is_found: bool = False

			for attribute_type in self.sources.keys():
				if attribute in self.sources[attribute_type]:
					is_found = True
					break

			if not is_found:
				raise exceptions.utils.classificator.MissingInSourcesError(attribute)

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

		if messages:
			return messages

		self.__flags = self.__parser.parse_flags(self.lines)
		self.__operations = self.__interpreter.build_operations()

		messages += self.__check_register()

		if messages:
			return messages

		self.__lowercased_operations = MappingProxyType({
			key.lower(): value
			for key, value in self.__operations.items()
		}) if self.is_flag_activated(Flag.ignorecase) else MappingProxyType({})

		return ()

	def process_title(self, data: "BaseTitleData") -> tuple[str, ...]:
		"""
		Process title genres and tags.

		Args:
			title (BaseTitleController[BaseTitleData]): Title controller.

		Returns:
			tuple[str, ...]: Purged attributes.
		"""

		attributes: dict[AttributeType, list[str]] = {}
		purged: list[str] = []

		deep_merge(attributes, self.__process_title_attributes(purged, data.genres))
		deep_merge(attributes, self.__process_title_attributes(purged, data.tags))

		data.set_genres(attributes.get(AttributeType.genre, ()))
		data.set_tags(attributes.get(AttributeType.tag, ()))
		data.set_franchises(attributes.get(AttributeType.franchise, ()))

		for person_name in attributes.get(AttributeType.person, ()):
			if not data.find_person(person_name):
				data.add_person(Person(person_name))

		return tuple(purged)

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

	def __process_title_attributes(self, purged: list[str], attributes: "Sequence[str]") -> dict[AttributeType, list[str]]:
		"""
		Process title attributes.

		Args:
			purged (list[str]): List to store purged attributes.
			attributes (Sequence[str]): Title attributes.

		Returns:
			dict[AttributeType, list[str]]: Processed attributes.

		Raises:
			exceptions.utils.classificator.ClassificationError: Description.
		"""

		results: dict[AttributeType, list[str]] = {}

		for attribute in attributes:
			action: tuple[ClassifiedAttribute, ...] | Action = self.classify(attribute)

			if not isinstance(action, tuple):

				if action is Action.PURGE:
					purged.append(attribute)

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
