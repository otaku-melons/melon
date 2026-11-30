from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from ....utils.classificator.enums import AttributeType

class ClassificationError(Exception):
	"""Exception: classification script error."""

	def __init__(self, message: str):
		"""
		Exception: classification script error.

		Args:
			message (str): Error message.
		"""

		super().__init__(message)

class IncludeDeniedError(Exception):
	"""Exception: include denied."""

	def __init__(self):
		"""Exception: include denied."""

		super().__init__("Modules can be included only from script entry point.")

class MissingInRegisterError(Exception):
	"""Exception: attribute mutation result missing in register."""

	def __init__(self, attribute_type: "AttributeType", result: str):
		"""
		Exception: attribute mutation result missing in register.

		Args:
			attribute_type (AttributeType): Attribute type.
			result (str): Attribute mutation result.
		"""

		super().__init__(f"{attribute_type.name.title()}({result})")

class UntypedAttributeError(Exception):
	"""Exception: untyped attribute."""

	def __init__(self, attribute: str):
		"""
		Exception: untyped attribute.

		Args:
			attribute (str): Attribute.
		"""

		super().__init__(attribute)
