"""Links in a paragraph."""

from ..shared import Parented
from .run import Run


class Hyperlink(Parented):
    def __init__(self, hyperlink, parent):
        super().__init__(parent)
        self._hyperlink = self._element = hyperlink

    @property
    def address(self):
        """The address without its fragment; empty for a link inside the document."""
        rId = self._hyperlink.rId
        return self._parent.part.rels[rId].target_ref if rId else ""

    @property
    def contains_page_break(self):
        return bool(self._hyperlink.lastRenderedPageBreaks)

    @property
    def fragment(self):
        """The part of the address after `#`, or a bookmark."""
        return self._hyperlink.anchor or ""

    @property
    def runs(self):
        return [Run(r, self._parent) for r in self._hyperlink.r_lst]

    @property
    def text(self):
        return self._hyperlink.text

    @property
    def url(self):
        """The whole address; empty for a link inside the document."""
        address, fragment = self.address, self.fragment
        return "%s#%s" % (address, fragment) if address and fragment else address or ""
