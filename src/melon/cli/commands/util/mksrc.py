from typing import TYPE_CHECKING, override

from dublib.functions.filesystem import json

from ...base.templates import T_SingleParserRequired
from ..melon._base import CommandProcessorTemplate

if TYPE_CHECKING:
	from pathlib import Path

	from dublib.cli.terminalyzer import CommandEntity, CommandModel

	from ....core.base.source_operator.enums import AttributeType
	from ...base.structs import PreparedData

class CommandProcessor(CommandProcessorTemplate[T_SingleParserRequired]):
	"""Command processor."""

	@override
	def _build_model(self, model: "CommandModel") -> "CommandModel":
		"""
		Build commands model.

		Args:
			model (CommandModel): Commands model.

		Returns:
			CommandModel: Commands model.
		"""

		self._add_parser_position()
		self._add_mirror_key()

		return model

	@override
	def _export_description(self) -> str:
		"""
		Export command description.

		Returns:
			str: Description.
		"""

		return "Make attributes sources file for classificator."

	@override
	def _parse_parameters(self, entity: "CommandEntity", prepared_data: "PreparedData") -> T_SingleParserRequired:
		"""
		Parse command parameters.

		Args:
			entity (CommandEntity): Command entity.
			prepared_data (PreparedData): Prepared from templates data.

		Returns:
			PARAMS: Command parameters.
		"""

		return T_SingleParserRequired(
			required_parser = prepared_data.required_parsers[0],
		)

	@override
	def _process(self, parameters: T_SingleParserRequired) -> bool | None:
		"""
		Process command.

		Args:
			parameters (T_SingleParserRequired): Required by command parameters.

		Returns:
			bool | None: `False` if processing failed.
		"""

		source_operator = self._launch_source_operator(parameters.required_parser)
		available_types: set[AttributeType] = source_operator.implemented_attributes_getters

		if not available_types:
			self.printer.warning("No attributes getters provided by parser.")
			return

		sources: dict[str, tuple[str, ...]] = {}

		for attribute_type in available_types:
			attributes: tuple[str, ...] | None = source_operator.get_attributes(attribute_type)

			if attributes is None:
				raise NotImplementedError(f"Getter for {attribute_type} attribute type.")

			sources[attribute_type.value] = attributes
			self.printer.emit(f"{attribute_type.value.title()} received: {len(attributes)}.")

		parser_config_directory: Path = self.system_objects.options.CONFIGS_DIR / source_operator.parser_name
		parser_config_directory.mkdir(exist_ok = True)
		script_directory: Path = parser_config_directory / "classificator"
		script_directory.mkdir(exist_ok = True)
		sources_file: Path = script_directory / "sources.json"
		is_exists: bool = sources_file.exists()

		json.write(sources_file, sources, atomic = self.system_objects.options.ATOMIC_WRITE)

		if is_exists:
			self.printer.warning("File overwritten.")
