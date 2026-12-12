from dataclasses import dataclass
from typing import TYPE_CHECKING, override

from ....core.base.formats.base_format.enums import By
from ....utils.collector import Collector
from ...base.presets import ProcessorWithClassificator
from ...base.signals import ProcessorSignal
from ...base.templates import T_SingleParserRequired

if TYPE_CHECKING:
	from pydantic import BaseModel

	from dublib.cli.terminalyzer import CommandEntity, CommandModel

	from ....core.base.formats.base_format.controller import BaseTitleController
	from ....core.base.parser import BaseParser
	from ....core.base.source_operator import BaseSourceOperator, ContentType
	from ...base.structs import PreparedData

@dataclass(frozen = True)
class Parameters(T_SingleParserRequired):
	"""Required by command processor parameters."""

	target: str | None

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

		position = model.create_position("TARGET", "Target to processing.", important = True)
		position.add_flag("-all", description = "Process all local titles.")
		position.set_argument(description = "Title filename with or without suffix.")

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

		value: str = entity.get_position_value("TARGET", expected_type = str, important = True)
		target: str | None = None

		if value != "-all":
			if not value.endswith(".json"):
				value += ".json"

			target = value

		return Parameters(
			required_parser = prepared_data.required_parsers[0],
			target = target,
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

		if signal := self._initialize_classificator(parameters.required_parser.configs_directory):
				return signal

		if not self.classificator:
			self.printer.error("Classification script not found.")
			return

		parser: BaseParser[BaseSourceOperator, BaseModel, BaseTitleController] | None = None
		targets: tuple[str, ...] = self.__get_targets(parameters, source_operator)
		targets_count: int = len(targets)

		for index in range(targets_count):
			target: str = targets[index]
			typing_result = source_operator.get_content_type_by_file(target)
			current_content_type: ContentType | None = typing_result.content_type

			if not current_content_type or not typing_result.slug:
				self.printer.error("Unprocessable title.")
				continue

			if parser is None or parser.content_type is not current_content_type:
				parser = source_operator.launch_parser(current_content_type)

			title = parser.init_empty_title(typing_result.slug)
			progress: str = self.__get_progress(index, targets_count)

			if title.load(target, By.Filename):
				self.printer.emit(f"{progress}Loaded file: [i]{target}[/i].")
			else:
				self.printer.error(f"{progress}Unable load file: [b]{target}[/b].")
				return

			if self._process_title_attributes(title.data):
				self.printer.error("Processing failed.")
				continue

			saving_result = parser.save()
			self.printer.templates.parsing.saving_result(saving_result)

	def __get_progress(self, index: int, total: int) -> str:
		"""
		Generate progress substring.

		Args:
			index (int): Target index.
			total (int): Targets count.

		Returns:
			str: Progress substring.
		"""

		# TODO: Use progress template.

		if total < 2:
			return ""

		index += 1

		return f"[{index}/{total}] "

	def __get_targets(self, parameters: Parameters, source_operator: "BaseSourceOperator") -> tuple[str, ...]:
		"""
		Get processing targets.

		Args:
			parameters (Parameters): Required by command processor parameters.
			source_operator (BaseSourceOperator): Source operator.

		Returns:
			tuple[str, ...]: Targets filenames.
		"""

		if parameters.target:
			return (parameters.target,)

		collector = Collector(source_operator, sync = False)
		self.printer.emit("Collecting targets…")
		descriptors = collector.collect_local().descriptors

		return tuple(descriptor.filename for descriptor in descriptors if descriptor.filename)
