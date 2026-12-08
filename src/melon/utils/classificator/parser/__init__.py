import shlex
from types import MappingProxyType
from typing import TYPE_CHECKING

from ....core import exceptions
from ....core.base.source_operator.enums import AttributeType
from ..reader.structs import ExecutableLine
from .enums import Flag
from .structs import DirectiveData, MutatorData

if TYPE_CHECKING:
	from collections.abc import Sequence

class Parser:
	"""Script parser."""

	def parse_flags(self, lines: "Sequence[ExecutableLine]") -> tuple[Flag, ...]:
		"""
		Parse flags.

		Args:
			lines (Sequence[ExecutableLine]): Script executable lines.

		Returns:
			tuple[Flag, ...]: Activated flags.
		"""

		flags: list[Flag] = []

		for line in lines:
			if line.value.startswith("!"):
				name: str = line.value.lstrip("!").split("=", maxsplit = 1)[0].strip()
				flags.append(Flag(name))
			else:
				return tuple(flags)

		return ()

	def parse_directive(self, line: ExecutableLine) -> DirectiveData | None:
		"""
		Parse directive data.

		Args:
			line (ExecutableLine): Script executable line.

		Returns:
			DirectiveData | None: Directive data or `None` if unable parse.
		"""

		if not line.value.startswith("@"):
			return

		raw_line: str = line.value.lstrip("@").rstrip("]")
		segments: tuple[str, ...] = tuple(raw_line.split("[", maxsplit = 1))
		name: str = segments[0].strip()

		if len(segments) == 1:
			return DirectiveData(name)

		values: tuple[str, ...] = tuple(element.strip() for element in segments[1].split(","))

		return DirectiveData(name, values)

	def parse_mutator(self, line: ExecutableLine) -> MutatorData:
		"""
		Parse mutator data.

		Args:
			line (ExecutableLine): Script executable line.

		Returns:
			MutatorData: Mutator data.

		Raises:
			ClassificationError: Too few parameters for mutator.
		"""

		segments: tuple[str, ...] = tuple(shlex.split(line.value))
		segments_count: int = len(segments)
		original: str = segments[0]

		if segments_count == 1:
			return MutatorData(original)

		if segments_count > 3:
			raise exceptions.utils.classificator.ClassificationError(f"Too many parameters for \"{original}\" mutator.")

		if segments_count == 2:
			raise exceptions.utils.classificator.ClassificationError(f"Incorrect parameters count for \"{original}\" mutator.")

		if segments_count == 3 and segments[1] != ">":
			raise exceptions.utils.classificator.ClassificationError(f"Incorrect operator syntax for \"{original}\" mutator.")

		targets: tuple[str, ...] = segments[2:]

		if not targets:
			raise exceptions.utils.classificator.ClassificationError(f"Too few parameters for \"{original}\" mutator.")

		results: dict[AttributeType | None, list[str]] = {}

		for target in targets:

			if len(target) > 2 and target[1] == ":":
				target_value: str = target[2:]
				target_type: AttributeType = self.__get_attribute_type_by_first_letter(target[0])
				results.setdefault(target_type, []).append(target_value)

			else:
				results.setdefault(None, []).append(target)

		return MutatorData(
			value = original,
			results = MappingProxyType({key: tuple(value) for key, value in results.items()}),
		)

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
