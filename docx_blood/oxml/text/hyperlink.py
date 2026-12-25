"""The element class of a hyperlink."""

from ... import _native as N
from ..._native import A
from ..simpletypes import ST_OnOff, ST_String, XsdString
from ..xmlchemy import BaseOxmlElement, OptionalAttribute, ZeroOrMore


class CT_Hyperlink(BaseOxmlElement):
    """`w:hyperlink`."""

    rId = OptionalAttribute("r:id", XsdString)
    anchor = OptionalAttribute("w:anchor", ST_String)
    history = OptionalAttribute("w:history", ST_OnOff, default=True)
    r = ZeroOrMore("w:r")

    @property
    def lastRenderedPageBreaks(self):
        return self.xpath("./w:r/w:lastRenderedPageBreak")

    @property
    def text(self):
        return N.words(A, self._t.h, self._i, 2)
