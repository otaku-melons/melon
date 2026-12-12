from dataclasses import dataclass
from typing import TYPE_CHECKING, override

from ....core import exceptions
from ....core.base.formats.base_format.enums import By
from ...base.presets import ProcessorWithClassificator
from ...base.signals import ProcessorSignal
from ...base.templates import T_SingleParserRequired

if TYPE_CHECKING:
	from dublib.cli.terminalyzer import CommandEntity, CommandModel

	from ...base.structs import PreparedData

@dataclass(frozen = True)
class Parameters(T_SingleParserRequired):
	"""Required by command processor parameters."""

	filename: str

class CommandProcessor(ProcessorWithClassificator[Parameters]):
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

		position = model.create_position("FILE", "Title filename with or without suffix.", important = True)
		position.set_argument()

		self._add_parser_position(key = "--use")

		return model

	@override
	def _export_description(self) -> str:
		"""
		Export command description.

		Returns:
			str: Description.
		"""

		return "Process titles tags and genres with classificator."

	@override
	def _parse_parameters(self, entity: "CommandEntity", prepared_data: "PreparedData") -> Parameters:
		"""
		Parse command parameters.

		Args:
			entity (CommandEntity): Command entity.
			prepared_data (PreparedData): Prepared from templates data.

		Returns:
			PARAMS: Command parameters.
		"""

		filename: str = entity.get_position_value("FILE", expected_type = str, important = True)

		if not filename.endswith(".json"):
			filename += ".json"

		return Parameters(
			required_parser = prepared_data.required_parsers[0],
			filename = filename,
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

		source_operator = self._launch_source_operator(parameters.required_parser)
		typing_result = source_operator.get_content_type_by_file(parameters.filename)

		if not typing_result.slug or not typing_result.content_type:
			raise exceptions.parsing.ParsingError("Unprocessable title.")

		parser = source_operator.launch_parser(typing_result.content_type)
		title = parser.init_empty_title(typing_result.slug)

		if title.load(parameters.filename, By.Filename):
			self.printer.emit(f"Loaded file: [i]{parameters.filename}[/].")
		else:
			self.printer.error(f"Unable load file: [b]{parameters.filename}[/].")
			return

		if signal := self._initialize_classificator(parameters.required_parser.configs_directory):
			return signal

		if not self.classificator:
			self.printer.error("Classification script not found.")
			return

		if signal := self._process_title_attributes(title.data):
			return signal

		saving_result = parser.save()
		self.printer.templates.parsing.saving_result(saving_result)
