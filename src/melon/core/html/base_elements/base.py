import warnings
from abc import ABC, abstractmethod

from bs4 import BeautifulSoup, MarkupResemblesLocatorWarning

warnings.filterwarnings("ignore", category = MarkupResemblesLocatorWarning)

class BaseElement(ABC):
	"""Base chapter element."""

	def __init__(self):
		"""Base chapter element."""

		self._post_init()

	def to_html(self) -> str | None:
		"""
		Convert element to HTML representation.

		Returns:
			str | None: HTML representation of element.
		"""

		return self._to_html() or None

	@property
	def element_tag(self) -> str:
		"""Element tag name."""

		return self._export_element_tag()

	@abstractmethod
	def _export_element_tag(self) -> str:
		"""
		Export element main tag name.

		Returns:
			str: Element main tag name.
		"""

		return ""

	def _parse(self, text: BeautifulSoup | str, parser: str = "html.parser") -> BeautifulSoup:
		"""
		Parse text with `BeautifulSoup`.

		Args:
			text (BeautifulSoup | str): Text to parsing or parsed object. If object parser is not function parser will be reparsed.
			parser (str, optional): Parser type.

		Returns:
			BeautifulSoup: Parsed text.
		"""

		if isinstance(text, BeautifulSoup):
			if text.builder.NAME == parser:
				return text
			else:
				text = str(text)

		return BeautifulSoup(text, parser)

	def _post_init(self):
		"""Execute after instance initialization."""

		pass

	@abstractmethod
	def _to_html(self) -> str:
		"""
		Convert element to HTML representation.

		Returns:
			str: HTML representation of element.
		"""

		pass
