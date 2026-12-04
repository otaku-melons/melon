from importlib import resources
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import TypeAdapter

from dublib.functions.data import dictionary
from dublib.functions.filesystem import json

from ....base.parser.components.manifest import ParserManifest
from ....base.parser.components.settings import ParserSettings
from ....base.parser.components.settings.models import SettingsModel
from ....base.parser.enums import ContentType
from ....base.source_operator import BaseSourceOperator
from ...options.enums import DefaultDirectory
from ..enums import ExportResult, ExportStrategy
from ..extensions.manager import ExtensionsManager
from ..functions import export_package_settings

if TYPE_CHECKING:
	from importlib.metadata import EntryPoint
	from types import ModuleType

	from ... import SystemObjects
	from .manager import ParsersManager

class ParserOperator:
	"""Parser operator."""

	def __init__(self, parsers_manager: "ParsersManager", entry_point: "EntryPoint"):
		"""
		Parser operator.

		Args:
			parsers_manager (ParsersManager): Parsers manager.
			entry_point (EntryPoint): Parser entry point.
		"""

		self.__parsers_manager: ParsersManager = parsers_manager
		self.__entry_point: EntryPoint = entry_point

		self.__extensions_manager: ExtensionsManager = ExtensionsManager(self)

		self.__manifest: ParserManifest = ParserManifest(self.system_objects, self.name)
		self.__settings: ParserSettings = ParserSettings(self)
		self.__supported_content_types: tuple[ContentType, ...] = self.__get_supported_content_types()

	def export_settings(self, strategy: ExportStrategy = ExportStrategy.Skip) -> ExportResult:
		"""
		Export parser settings into configs directory.

		Args:
			strategy (ExportStrategy): Settings export strategy.

		Returns:
			ExportResult: Export result.
		"""

		adapter: TypeAdapter[SettingsModel] = TypeAdapter(SettingsModel)
		base_settings: dict[str, Any] = adapter.dump_python(SettingsModel())

		if self.settings.preset_path.exists():
			buffer: dict[str, Any] = json.read(self.settings.preset_path)
			base_settings = dictionary.deep_merge(base_settings, buffer, uniqueness = True)

		return export_package_settings(self.system_objects, self.configs_directory, self.name, base_settings, strategy)

	def launch(self) -> "BaseSourceOperator":
		"""
		Launch source operator.

		Returns:
			BaseSourceOperator: Source operator.

		Raises:
			TypeError: Incorrect type of source operator.
		"""

		parser_module: ModuleType = self.__entry_point.load()
		source_operator_type: type[BaseSourceOperator] = parser_module.SourceOperator

		if not issubclass(source_operator_type, BaseSourceOperator):
			raise TypeError(f"Incorrect type of source operator: {source_operator_type}.")

		return source_operator_type(self)

	@property
	def configs_directory(self) -> Path:
		"""
		Parser configs directory.

		Guarantees that an exists parser configs directory is returned.

		Raises:
			FileNotFoundError: Non-default directory doesn't exists.
		"""

		configs_directory: Path = self.system_objects.options.CONFIGS_DIR

		if not configs_directory.exists():

			if configs_directory == DefaultDirectory.CONFIGS.value:
				configs_directory.mkdir()
			else:
				FileNotFoundError(configs_directory)

		parser_configs_directory: Path = self.system_objects.options.CONFIGS_DIR / self.name
		parser_configs_directory.mkdir(exist_ok = True)

		return parser_configs_directory

	@property
	def content_types(self) -> tuple[ContentType, ...]:
		"""Supported content types."""

		return self.__supported_content_types

	@property
	def entry_point(self) -> "EntryPoint":
		"""Parser entry point."""

		return self.__entry_point

	@property
	def extensions(self) -> "ExtensionsManager":
		"""Extensions manager."""

		return self.__extensions_manager

	@property
	def manifest(self) -> ParserManifest:
		"""Parser manifest."""

		return self.__manifest

	@property
	def name(self) -> str:
		"""Parser name."""

		return self.__entry_point.name

	@property
	def settings(self) -> ParserSettings:
		"""Parser settings."""

		return self.__settings

	@property
	def system_objects(self) -> "SystemObjects":
		"""System objects collection."""

		return self.__parsers_manager.system_objects

	@property
	def temp_directory(self) -> Path:
		"""Parser temp directory path."""

		return self.__parsers_manager.system_objects.temper.get_parser_temp_directory(self.name)

	@property
	def version(self) -> str | None:
		"""Parser version."""

		if not self.__entry_point.dist:
			return

		return self.__entry_point.dist.version

	def __get_supported_content_types(self) -> tuple[ContentType, ...]:
		"""
		Get supported content types from parser modules.

		:return: Supported content types.
		:rtype: tuple[ContentType, ...]
		"""

		package_resources = resources.files(self.name)
		supported_types: list[ContentType] = []

		for content_type in ContentType:
			if package_resources.joinpath(f"{content_type.value}.py").is_file():
				supported_types.append(content_type)

		return tuple(supported_types)
