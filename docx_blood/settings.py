"""Document settings."""

from ._proxy import through
from .shared import ElementProxy


class Settings(ElementProxy):
    def __init__(self, element, parent=None):
        super().__init__(element, parent)
        self._settings = element

    odd_and_even_pages_header_footer = through(
        "_settings", "evenAndOddHeaders_val", "Whether even pages have headers and footers of their own."
    )
