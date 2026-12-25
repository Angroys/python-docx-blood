"""Element classes for the document and its body."""

from .. import _native as N
from .xmlchemy import BaseOxmlElement, ZeroOrMore, ZeroOrOne


class CT_Document(BaseOxmlElement):
    """`w:document`."""

    body = ZeroOrOne("w:body")

    @property
    def sectPr_lst(self):
        return self.xpath("./w:body/w:p/w:pPr/w:sectPr | ./w:body/w:sectPr")


class CT_Body(BaseOxmlElement):
    """`w:body`. The `w:sectPr` of the last section stays at the end."""

    p = ZeroOrMore("w:p", None)
    tbl = ZeroOrMore("w:tbl", None)
    sectPr = ZeroOrOne("w:sectPr", None)

    def add_section_break(self):
        """Ends the last section here and returns the `w:sectPr` of the new one, without headers and footers."""
        last = self.get_or_add_sectPr()
        self.add_p().set_sectPr(last.clone())
        for e in last.xpath("w:headerReference|w:footerReference"):
            last.remove(e)
        return last

    def clear_content(self):
        N.clear(self._t.h, self._i, b"w:sectPr", 8)

    @property
    def inner_content_elements(self):
        return self.xpath("./w:p | ./w:tbl")
