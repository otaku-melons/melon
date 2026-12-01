from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from ...base.source_operator.enums import AttributeType

class BaseClassificatorError(Exception):
	"""Base classification exception."""

	pass

class ClassificationError(BaseClassificatorError):
	"""Exception: classification script error."""

	def __init__(self, message: str):
		"""
		Exception: classification script error.

		Args:
			message (str): Error message.
		"""

		super().__init__(message)

class IncludeDeniedError(BaseClassificatorError):
	"""Exception: include denied."""

	def __init__(self):
		"""Exception: include denied."""

		super().__init__("Modules can be included only from script entry point.")

class MissingInRegisterError(BaseClassificatorError):
	"""Exception: attribute mutation result missing in register."""

	def __init__(self, attribute_type: "AttributeType", result: str):
		"""
		Exception: attribute mutation result missing in register.

		Args:
			attribute_type (AttributeType): Attribute type.
			result (str): Attribute mutation result.
		"""

		super().__init__(f"{attribute_type.name.title()}({result})")

class MissingInSourcesError(BaseClassificatorError):
	"""Exception: attribute missing in sources."""

	def __init__(self, attribute: str):
		"""
		Exception: attribute missing in sources.

		Args:
			attribute (str): Attribute.
		"""

		super().__init__(attribute)

class UntypedAttributeError(BaseClassificatorError):
	"""Exception: untyped attribute."""

	def __init__(self, attribute: str):
		"""
		Exception: untyped attribute.

		Args:
			attribute (str): Attribute.
		"""

		super().__init__(attribute)
