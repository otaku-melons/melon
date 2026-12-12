from dataclasses import dataclass
from typing import TYPE_CHECKING, override

from rich.table import Table

from ...base import BaseCommandProcessor
from ...base.signals import ProcessorSignal
from ...base.structs import ProcessorOptions
from ...base.templates import BaseParameters

if TYPE_CHECKING:
	from dublib.cli.terminalyzer import CommandEntity, CommandModel

	from ...base.structs import PreparedData

@dataclass(frozen = True)
class Parameters(BaseParameters):
	"""Required by command processor parameters."""

	is_extensions: bool

class CommandProcessor(BaseCommandProcessor[Parameters]):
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

		model.base.add_flag("-e", description = "Print extensions list.")

		return model

	@override
	def _export_description(self) -> str:
		"""
		Export command description.

		Returns:
			str: Description.
		"""

		return "List installed parsers."

	@override
	def _export_options(self) -> ProcessorOptions:
		"""
		Export processor options.

		Returns:
			ProcessorOptions: Processor options.
		"""

		return ProcessorOptions(use_timer = False, check_parsers_dependencies = False)

	@override
	def _parse_parameters(self, entity: "CommandEntity", prepared_data: "PreparedData") -> Parameters:
		"""
		Parse command parameters.

		Args:
			entity (CommandEntity): Command entity.
			prepared_data (PreparedData): Prepared from templates data.

		Returns:
			Parameters: Command parameters.
		"""

		return Parameters(
			is_extensions = entity.check_flag("-e"),
		)

	@override
	def _process(self, parameters: Parameters) -> ProcessorSignal | None:
		"""
		Process command.

		Args:
			parameters (Parameters): Required by command parameters.

		Returns:
			ProcessorSignal | None: Optional command processor signal.
		"""

		if parameters.is_extensions:
			self.__print_extensions_table()

		else:
			self.__print_parsers_table()

	def __print_extensions_table(self):
		"""Print extensions table."""

		table = Table(box = None, header_style = "bold", pad_edge = False)

		for column in ("Name", "Parser", "Version"):
			table.add_column(column)

		for parser_name in self.system_objects.manager.installed_parsers_names:
			parser_operator = self.system_objects.manager.get_operator(parser_name)

			for extension_data in parser_operator.extensions.entry_points:
				name: str = extension_data.name.split("_", maxsplit = 1)[-1]
				version: str | None = extension_data.dist.version if extension_data.dist else None

				table.add_row(name, parser_name, version)

		self.printer.table(table)

	def __print_parsers_table(self):
		"""Print parsers table."""

		table = Table(box = None, header_style = "bold", pad_edge = False)

		for column in ("Name", "Version", "Content", "Source", "Collect", "Attributes"):
			table.add_column(column)

		for entry_point in self.system_objects.manager.entry_points:
			parser_operator = self.system_objects.manager.get_operator(entry_point.name)
			source_operator = parser_operator.launch()

			name: str = f"[yellow]{entry_point.name}[/yellow]"
			version: str | None = entry_point.dist.version if entry_point.dist else None
			content: str = ", ".join(content_type.value[0] for content_type in parser_operator.content_types)
			source: str = f"[cyan]https://{parser_operator.manifest.domain}[/cyan]"
			collect: str = "[green]true[/green]" if source_operator.is_collector_implemented else "[red]false[/red]"
			attributes: str = ", ".join(sorted(element.value[0] for element in source_operator.implemented_attributes_getters))

			table.add_row(name, version, content, source, collect, attributes)

		self.printer.table(table)

