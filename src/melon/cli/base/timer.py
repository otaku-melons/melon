import time

import humanize

class Timer:
	"""Execution timer."""

	def __init__(self):
		"""Execution timer."""

		self.__start_time: float = time.monotonic()

	def get_remaining_time(self, progress: float) -> float | None:
		"""
		Get remaining execution time.

		Args:
			progress (float): Execution progress.

		Returns:
			float | None: Remaining time or `None` if unprocessable.

		Raises:
			ValueError: Progress must be from 0 to 1.
		"""

		if progress > 1 or progress < 0:
			raise ValueError("Progress must be from 0 to 1.")

		if progress == 0:
			return

		if progress == 1.0:
			return 0.0

		elapsed: float = self.elapsed
		total_estimated: float = elapsed / progress

		return total_estimated - elapsed

	def humanize_time(self, time: float) -> str:
		"""
		Himanize time.

		Args:
			time (float): Time in seconds.

		Returns:
			str: Humanized time.
		"""

		if time < 60:
			return humanize.precisedelta(time, format = "%0.3f")
		else:
			return humanize.naturaldelta(time)

	def restart(self):
		"""Restart timer."""

		self.__start_time = time.monotonic()

	@property
	def elapsed(self) -> float:
		"""Elapsed time."""

		return time.monotonic() - self.__start_time
