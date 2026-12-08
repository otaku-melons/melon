from pathlib import Path
from types import MappingProxyType
from typing import Literal

from dublib.functions.filesystem import json, text

from ....core import exceptions
from ....core.base.source_operator.enums import AttributeType
from .structs import ExecutableLine

class Reader:
	"""Script reader."""

	def __init__(self, entry_point: Path):
		"""
		Script reader.

		Args:
			entry_point (Path): Entry point file path.
		"""

		self.__entry_point: Path = entry_point

		self.reload()

	def reload(self):
		"""Reload script data."""

		self.__lines: tuple[ExecutableLine, ...] = self.__read_script()
		self.__register: MappingProxyType[AttributeType, tuple[str, ...]] | None = self.__read_json("register")
		self.__sources: MappingProxyType[AttributeType, tuple[str, ...]] | None = self.__read_json("sources")

	@property
	def entry_point(self) -> Path:
		"""Script entry point."""

		return self.__entry_point

	@property
	def lines(self) -> tuple[ExecutableLine, ...]:
		"""Script executable lines."""

		return self.__lines

	@property
	def register(self) -> MappingProxyType[AttributeType, tuple[str, ...]] | None:
		"""Attributes register."""

		return self.__register

	@property
	def sources(self) -> MappingProxyType[AttributeType, tuple[str, ...]] | None:
		"""Attributes sources."""

		return self.__sources

	def __include(self, line: ExecutableLine) -> list[ExecutableLine]:
		"""
		Include script module.

		Args:
			line (ExecutableLine): Script executable line.

		Returns:
			list[ExecutableLine]: Included executable lines.
		"""

		module: str = line.value.lstrip("$")
		script_file: Path = self.entry_point.parent / f"{module}.mcs"

		return self.__read(script_file, entry_point = False)

	def __read(self, script_file: Path, entry_point: bool) -> list[ExecutableLine]:
		"""
		Read script file.

		Args:
			script_file (Path): Path to script file.
			entry_point (bool): Is file entry point.

		Returns:
			list[ExecutableLine]: Script executable lines.

		Raises:
			IncludeDeniedError: Include denied.
		"""

		script_lines: list[str] = text.read(script_file, split = True, strip_level = 1)
		executable_lines: list[ExecutableLine] = []

		for index in range(len(script_lines)):
			line: str = script_lines[index]
			line_number: int = index + 1

			if not line or line.startswith("#"):
				continue

			buffer = ExecutableLine(script_file.stem, entry_point, line_number, line)

			if line.startswith("$"):

				if not entry_point:
					raise exceptions.utils.classificator.IncludeDeniedError()

				executable_lines += self.__include(buffer)
				continue

			executable_lines.append(buffer)

		executable_lines.append(ExecutableLine(script_file.stem, entry_point, -1, "@drop"))

		return executable_lines

	def __read_json(self, file_type: Literal["register", "sources"]) -> MappingProxyType[AttributeType, tuple[str, ...]] | None:
		"""
		Read JSON (register or sources).

		Args:
			file_type (Literal["register", "sources"]): File type: register or sources.

		Returns:
			MappingProxyType[AttributeType, tuple[str, ...]] | None: JSON data or `None` if not found.
		"""

		file_path: Path = self.entry_point.parent / f"{file_type}.json"

		if not file_path.exists():
			return

		raw_data: dict[str, list[str]] = json.read(file_path)
		data: dict[AttributeType, tuple[str, ...]] = {}

		for attribute_type in AttributeType:
			data[attribute_type] = tuple(raw_data.get(attribute_type.value, ()))

		return MappingProxyType(data)

	def __read_script(self) -> tuple[ExecutableLine, ...]:
		"""
		Read script executable lines.

		Returns:
			tuple[ExecutableLine, ...]: Script executable lines.
		"""

		return tuple(self.__read(self.entry_point, entry_point = True))
