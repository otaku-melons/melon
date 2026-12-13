def string_to_number(number: str | None) -> float | int | None:
	"""
	Convert string number to integer or float.

	Args:
		number (str | None): Number to convert.

	Returns:
		float | int: Conversion result.
	"""

	if not number:
		return

	return float(number) if "." in number else int(number)
