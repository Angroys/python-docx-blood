"""The element class of a paragraph."""

from ... import _native as N
from ..._native import A
from ...enum.text import WD_ALIGN_PARAGRAPH
from ..parser import OxmlElement
from ..simpletypes import ST_String
from ..xmlchemy import BaseOxmlElement, ZeroOrMore, ZeroOrOne, value_property


class CT_P(BaseOxmlElement):
    """`w:p`."""

    pPr = ZeroOrOne("w:pPr", None)
    hyperlink = ZeroOrMore("w:hyperlink")
    r = ZeroOrMore("w:r")

    alignment = value_property("w:pPr/w:jc", "w:val", WD_ALIGN_PARAGRAPH)
    style = value_property("w:pPr/w:pStyle", "w:val", ST_String)

    def add_p_before(self):
        p = OxmlElement("w:p")
        self.addprevious(p)
        return p

    def clear_content(self):
        """Removes everything but the properties."""
        N.clear(self._t.h, self._i, b"w:pPr", 5)

    @property
    def inner_content_elements(self):
        return self.xpath("./w:r | ./w:hyperlink")

    @property
    def lastRenderedPageBreaks(self):
        return self.xpath("./w:r/w:lastRenderedPageBreak | ./w:hyperlink/w:r/w:lastRenderedPageBreak")

    def set_sectPr(self, sectPr):
        pPr = self.get_or_add_pPr()
        pPr._remove_sectPr()
        pPr._insert_sectPr(sectPr)

    @property
    def text(self):
        """The text of the runs and hyperlinks."""
        return N.words(A, self._t.h, self._i, 1)
