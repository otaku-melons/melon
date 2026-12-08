from dataclasses import dataclass

@dataclass(frozen = True)
class ExecutableLine:
	"""Script executable line."""

	module: str
	is_entry_point: bool

	number: int
	value: str
