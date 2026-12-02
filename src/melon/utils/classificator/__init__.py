from itertools import chain
from os import PathLike
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from dublib.functions.data.dictionary import deep_merge

from ...core import exceptions
from ...core.base.formats.base_format.person import Person
from ...core.base.source_operator.enums import AttributeType
from .enums import Action, Case, Flag
from .parser import Parser
from .reader import Reader
from .structs import ClassifiedAttribute, DirectiveData, ExecutableLine, WorkData

if TYPE_CHECKING:
	from collections.abc import Sequence

	from ...core.base.formats.base_format.data import BaseTitleData

class Classificator:
	"""Attributes classificator."""

	def __init__(self, entry_point: PathLike[str] | str):
		"""
		Attributes classificator.

		Args:
			entry_point (PathLike[str] | str): Script entry point.
		"""

		self.__entry_point: Path = Path(entry_point)

		self.__reader: Reader = Reader(self.entry_point)
		self.__parser: Parser = Parser()

		self.__lines: tuple[ExecutableLine, ...] = self.__reader.read_script()
		self.__flags: tuple[Flag, ...] = self.__parser.parse_flags(self.lines)
		self.__register: MappingProxyType[AttributeType, tuple[str, ...]] | None = self.__reader.read_json("register")
		self.__sources: MappingProxyType[AttributeType, tuple[str, ...]] | None = self.__reader.read_json("sources")

		self.__operations: MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action] = self.__build_operations()

		# Generated only if ignore case option enabled.
		self.__lowercased_operations: MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action] = MappingProxyType({
			key.lower(): value
			for key, value in self.__operations.items()
		}) if self.is_flag_activated(Flag.ignorecase) else MappingProxyType({})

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

	def validate(self) -> tuple[str, ...]:
		"""
		Validate mutation operations with sources and register if available.

		Returns:
			tuple[str, ...]: Errors messages.
		"""

		errors: list[str] = []

		if self.sources:
			sources_attributes: tuple[str, ...] = tuple(chain.from_iterable(self.sources.values()))

			for attribute in self.__operations.keys():
				if attribute not in sources_attributes:
					errors.append(f"Attribute \"{attribute}\" missing in sources.")

		if self.register:
			for results in self.__operations.values():

				if not isinstance(results, tuple):
					continue

				for result in results:
					if result.name not in self.register[result.type]:
						errors.append(f"Mutation result {result.type.name.title()}({attribute}) missing in register.")

		return tuple(errors)

	@property
	def entry_point(self) -> Path:
		"""Script entry point."""

		return self.__entry_point

	@property
	def lines(self) -> tuple["ExecutableLine", ...]:
		"""Script executable lines."""

		return self.__lines

	@property
	def register(self) -> "MappingProxyType[AttributeType, tuple[str, ...]] | None":
		"""Attributes register."""

		return self.__register

	@property
	def sources(self) -> "MappingProxyType[AttributeType, tuple[str, ...]] | None":
		"""Attributes sources."""

		return self.__sources

	def __build_operations(self) -> MappingProxyType[str, tuple[ClassifiedAttribute, ...] | Action]:  # noqa: C901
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

		for line in self.lines:

			# TODO: Cut options from script lines.
			if line.value.startswith("!"):
				continue

			if line.value.startswith("@"):
				self.__execute_directive(line, work_data)
				continue

			mutator = self.__parser.parse_mutator(line)
			if mutator.value in operations:
				raise exceptions.utils.classificator.ClassificationError(f"Mutation redefined: \"{mutator.value}\".")

			if work_data.is_delete:
				operations[mutator.value] = Action.DELETE
				continue

			if not mutator.results:

				if not work_data.current_type:
					raise exceptions.utils.classificator.UntypedAttributeError(mutator.value)

				name: str = self.__case_value(mutator.value, work_data)
				self.__search_in_register(work_data.current_type, name)
				operations[mutator.value] = (ClassifiedAttribute(
					name = name,
					type = work_data.current_type,
				),)

			buffer: list[ClassifiedAttribute] = []
			for attribute_type, results in mutator.results.items():
				attribute_type = attribute_type or work_data.current_type

				if attribute_type is None:
					raise exceptions.utils.classificator.UntypedAttributeError(mutator.value)

				for result in results:
					self.__search_in_register(attribute_type, result)
					buffer.append(ClassifiedAttribute(
						name = result,
						type = attribute_type,
					))
				operations[mutator.value] = tuple(buffer)

		return MappingProxyType(operations)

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

	def __execute_directive(self, line: ExecutableLine, work_data: WorkData):
		"""
		Execute directive.

		Args:
			line (ExecutableLine): Script executable line.
			work_data (WorkData): Script parsing process data.
		"""

		directive: DirectiveData | None = self.__parser.parse_directive(line)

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
