from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, override

from dublib.validators import ValidableType

from ....utils.cutter import Cutter
from ...base.presets import ProcessorWithMirrorKey
from ...base.signals import ProcessorSignal
from ...base.templates import T_ForceModeRequired, T_SingleParserRequired

if TYPE_CHECKING:
	from dublib.cli.terminalyzer import CommandEntity, CommandModel

	from ....core.system_objects.manager.parsers.operator import ParserOperator
	from ...base.structs import PreparedData

@dataclass(frozen = True)
class Parameters(T_ForceModeRequired, T_SingleParserRequired):
	"""Required by command processor parameters."""

	link: str
	directory: Path | None
	full_name: str | None
	name: str | None
	is_cut: bool

class CommandProcessor(ProcessorWithMirrorKey[Parameters]):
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

		position = model.create_position("URL", "Link to image.", important = True)
		position.set_argument(ValidableType.URL)

		self._add_parser_position(key = "--use")

		position = model.create_position("NAME", "Naming operation. By default save original.")
		position.add_key("--fullname", description = "Set full name with file extension.")
		position.add_key("--name", description = "Rename, but save original file extension.")

		self._add_force_mode_flag()

		model.base.add_flag("-no-cut", description = "Disable segments cut.")
		model.base.add_key("--dir", value_type = ValidableType.ExistingDirPath, description = "Output directory.")

		return model

	@override
	def _export_description(self) -> str:
		"""
		Export command description.

		Returns:
			str: Description.
		"""

		return "Download image by URL."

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

		return Parameters(
			required_parser = prepared_data.required_parsers[0],
			force_mode = prepared_data.force_mode,
			link = entity.get_position_value("URL", expected_type = str, important = True),
			directory = entity.get_key_value("--dir", expected_type = Path),
			full_name = entity.get_key_value("--fullname", expected_type = str),
			name = entity.get_key_value("--name", expected_type = str),
			is_cut = not entity.check_flag("-no-cut"),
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
		filename: str = source_operator.images_downloader.build_target_filename(
			url = parameters.link,
			filename = parameters.full_name or parameters.name,
			is_full_filename = bool(parameters.full_name),
		)

		future = self.printer.templates.images.start_downloading(filename)

		result = source_operator.download_image(
			url = parameters.link,
			directory = parameters.directory,
			filename = parameters.full_name or parameters.name,
			is_full_filename = bool(parameters.full_name),
			force_mode = parameters.force_mode,
		)

		future.result(result, show_path = True)

		if parameters.is_cut and result.path:
			self.__cut_image(parameters.required_parser, result.path)

	def __cut_image(self, parser_operator: "ParserOperator", image: Path):
		"""
		Cut images segments.

		Args:
			parser_operator (ParserOperator): Parser operator.
			image (Path): Path to image.
		"""

		cutter = Cutter(self.system_objects)
		templates: tuple[Path, ...] = cutter.get_templates_from_directory(parser_operator.configs_directory / "cutter")

		if not templates:
			return

		segments_removed: int = cutter.clean_image(image, templates)

		if segments_removed:
			self.printer.emit(f"Segments cut from image: {segments_removed}.")
