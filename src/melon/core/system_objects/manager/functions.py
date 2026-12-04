from typing import TYPE_CHECKING

from dublib.functions.data import dictionary
from dublib.functions.filesystem import json

from ...exceptions.parsers import CustomImportantDirectoryNotFoundError
from ..options.enums import DefaultDirectory
from .enums import ExportResult, ExportStrategy

if TYPE_CHECKING:
	from pathlib import Path

	from .. import SystemObjects

def export_package_settings(
	system_objects: "SystemObjects",
	configs_directory: "Path",
	package_name: str,
	base_settings: dict,
	strategy: ExportStrategy = ExportStrategy.Skip,
	) -> ExportResult:
	"""
	Export package settings.

	Args:
		system_objects (SystemObjects): System objects collection.
		configs_directory (Path): Parser configs directory.
		package_name (str): Package name.
		base_settings (dict): Base settings
		strategy (ExportStrategy): Settings export strategy.

	Returns:
		ExportResult: Export result.
	"""

	if not base_settings:
		return ExportResult.Missing

	is_atomic_write: bool = system_objects.options.ATOMIC_WRITE
	parser_name: str = package_name.split("_", maxsplit = 1)[0]

	if "_" in package_name:
		extension_name = package_name[len(parser_name) + 1:]
		storage_path: Path = configs_directory / f"{extension_name}.json"
	else:
		storage_path: Path = configs_directory / f"{package_name}.json"

	if storage_path.exists():

		match strategy:
			case ExportStrategy.Skip:
				return ExportResult.AlreadyExists

			case ExportStrategy.Overwrite:
				json.write(storage_path, base_settings, atomic = is_atomic_write)
				return ExportResult.Overwtitten

			case ExportStrategy.Merge:
				CurrentConfig: dict = json.read(storage_path)
				Config = dictionary.deep_merge(base_settings, CurrentConfig, uniqueness = True)
				json.write(storage_path, Config, atomic = is_atomic_write)
				return ExportResult.Merged

	json.write(storage_path, base_settings, atomic = is_atomic_write)

	return ExportResult.Exported

def get_important_directory(directory: "Path", directory_type: DefaultDirectory) -> "Path":
	"""
	If important directory default and not exists, create it.

	Args:
		directory (Path): Directory path.
		directory_type (DefaultDirectory): Default directory.

	Returns:
		Path: Directory path.

	Raises:
		CustomImportantDirectoryNotFoundError: Non-default directory soesn't exists.
	"""

	if not directory.exists():

		if directory == directory_type.value:
			directory.mkdir()
		else:
			raise CustomImportantDirectoryNotFoundError(directory)

	return directory
