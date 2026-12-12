from typing import TYPE_CHECKING

from dublib.cli.messages.types import MessageType
from dublib.validators import ValidableType

from ...utils.classificator import Classificator
from ..base import BaseCommandProcessor
from .signals import ProcessorSignal

if TYPE_CHECKING:
	from pathlib import Path

	from dublib.cli.terminalyzer import ModelsGroup

	from ...core.base.formats.base_format.data import BaseTitleData
	from ...core.system_objects import SystemObjects
	from ..base.templates import BaseParameters

class ProcessorWithClassificator[PARAMS: "BaseParameters"](BaseCommandProcessor[PARAMS]):
	"""Command processor preset."""

	def __init__(self, system_objects: "SystemObjects", group: "ModelsGroup"):
		"""
		Command processor preset.

		Args:
			system_objects (SystemObjects): System objects collection.
			group (ModelsGroup): Commands models group.
		"""

		super().__init__(system_objects, group)

		self._classificator: Classificator | None = None

	@property
	def classificator(self) -> Classificator | None:
		"""Attributes classificator."""

		return self._classificator

	def _add_no_classificator_flag(self):
		"""Add classificator disabling flag to command model."""

		self._model.base.add_flag("-no-classificator", description = "Disable title attributes classificator.")

	def _initialize_classificator(self, parser_configs_directory: "Path") -> ProcessorSignal | None:
		"""
		Initialize attributes classificator.

		Args:
			parameters (Parameters): Required by command parameters.

		Returns:
			ProcessorSignal | None: Optional command processor signal.
		"""

		script_entry_point: Path = parser_configs_directory / "classificator" / "main.mcs"

		if not script_entry_point.exists():
			return

		self._classificator = Classificator(script_entry_point)

		if messages := self._classificator.load_operations():
			has_errors: bool = False

			for message in messages:
				if message.type is MessageType.Error: has_errors = True
				self.printer.emit(message.text, message_type = message.type, origin = f"{message.line.module}.{message.line.number}")

			if has_errors:
				self.printer.error("Failed to process title attributes due to validation problems.", origin = "classificator")

			return ProcessorSignal.ERROR

	def _process_title_attributes(self, title_data: "BaseTitleData") -> ProcessorSignal | None:
		"""
		Process title_attributes.

		Args:
			title_data (BaseTitleData): Title data.

		Returns:
			ProcessorSignal | None: Optional command processor signal.
		"""

		if self.classificator:
			result = self.classificator.process_title(title_data)

			for attribute in result.not_found:
				self.printer.error(f"Operation not found for attribute \"{attribute}\".", origin = "classificator")

			if result.not_found:
				return ProcessorSignal.ERROR

			for attribute in result.purged:
				self.printer.warning(f"Attribute \"{attribute}\" purged.")

			self.printer.emit("Attributes classified.")

class ProcessorWithMirrorKey[PARAMS: "BaseParameters"](BaseCommandProcessor[PARAMS]):
	"""Command processor preset."""

	def _add_mirror_key(self):
		"""Add mirror key to command model."""

		self._internal_storage.is_mirror_available = True
		self._model.base.add_key("--mirror", value_type = ValidableType.Domain, description = "Source mirror to requests.")
