from typing import TYPE_CHECKING

from pydantic import BaseModel, TypeAdapter

if TYPE_CHECKING:
	from dublib.web_requestor import WebRequestor

	from ..core.base.source_operator import BaseSourceOperator
	from ..core.system_objects.printer.portals import Portals

class Fetcher:
	"""REST fetcher."""

	def __init__(self, source_operator: "BaseSourceOperator"):
		"""
		REST fetcher.

		Args:
			source_operator (BaseSourceOperator): Source operator.
		"""

		self.__source_operator: BaseSourceOperator = source_operator

	def get[T: "BaseModel"](self, url: str, model: type[T], params: dict[str, float | int | str] | None = None, error_message: str | None = None) -> T:
		"""
		Execute GET request and validate JSON response with [pydantic](https://github.com/pydantic/PYDANTIC) model.

		Args:
			url (str): URL.
			model (type[T]): Validation model.
			params (dict[str, float | int | str] | None): Request parameters.
			error_message (str | None): Error message if failed.

		Returns:
			T: Validated response data.
		"""

		response = self.requestor.get(url, params)

		if not response.ok or not response.json:
			self.portals.request_error(response, error_message)

		return TypeAdapter(model).validate_python(response.json)

	@property
	def portals(self) -> "Portals":
		"""Output portals."""

		return self.__source_operator.portals

	@property
	def requestor(self) -> "WebRequestor":
		"""Requests operator."""

		return self.__source_operator.requestor
