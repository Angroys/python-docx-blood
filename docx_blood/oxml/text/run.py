"""Element classes for runs and what is in them."""

from ... import _native as N
from ..._native import A
from ...shared import TextAccumulator
from ..drawing import CT_Drawing
from ..ns import qn
from ..parser import OxmlElement
from ..simpletypes import ST_BrClear, ST_BrType, ST_String
from ..xmlchemy import BaseOxmlElement, OptionalAttribute, ZeroOrMore, ZeroOrOne, value_property
from .pagebreak import CT_LastRenderedPageBreak


class CT_R(BaseOxmlElement):
    """`w:r`."""

    rPr = ZeroOrOne("w:rPr", None)
    br = ZeroOrMore("w:br")
    cr = ZeroOrMore("w:cr")
    drawing = ZeroOrMore("w:drawing")
    t = ZeroOrMore("w:t")
    tab = ZeroOrMore("w:tab")

    style = value_property("w:rPr/w:rStyle", "w:val", ST_String)

    def add_t(self, text):
        """Adds a `w:t` that keeps blanks at the ends of its text."""
        t = self._add_t(text=text)
        if len(text.strip()) < len(text):
            t.set(qn("xml:space"), "preserve")
        return t

    def add_drawing(self, inline_or_anchor):
        drawing = self._add_drawing()
        drawing.append(inline_or_anchor)
        return drawing

    def clear_content(self):
        """Removes everything but the properties."""
        N.clear(self._t.h, self._i, b"w:rPr", 5)

    @property
    def inner_content_items(self):
        """Text, drawings and page breaks in order; neighbouring text is one string."""
        items = []
        text = TextAccumulator()
        for e in self.xpath(
            "w:br | w:cr | w:drawing | w:lastRenderedPageBreak | w:noBreakHyphen | w:ptab | w:t | w:tab"
        ):
            if isinstance(e, (CT_Drawing, CT_LastRenderedPageBreak)):
                items.extend(text.pop())
                items.append(e)
            else:
                text.push(str(e))
        items.extend(text.pop())
        return items

    def insert_comment_range_end_and_reference_below(self, comment_id):
        self.addnext(self._new_comment_reference_run(comment_id))
        self.addnext(OxmlElement("w:commentRangeEnd", attrs={qn("w:id"): str(comment_id)}))

    def insert_comment_range_start_above(self, comment_id):
        self.addprevious(OxmlElement("w:commentRangeStart", attrs={qn("w:id"): str(comment_id)}))

    @property
    def lastRenderedPageBreaks(self):
        return self.xpath("./w:lastRenderedPageBreak")

    @property
    def text(self):
        """The text; a tab is `\\t`, a line break `\\n` and a hyphen that does not break `-`."""
        return N.words(A, self._t.h, self._i, 0)

    @text.setter
    def text(self, text):
        if type(text) is str:
            try:
                s = text.encode("utf-8")
            except UnicodeEncodeError:
                s = b"\0"
            if N.run_text(self._t.h, self._i, s, len(s)) == 1:
                return
        # Something is wrong with it, or it is a list of letters. Go through it until the error.
        self.clear_content()
        _RunContentAppender.append_to_run_from_text(self, text)

    def _new_comment_reference_run(self, comment_id):
        r = OxmlElement("w:r")
        r.style = "CommentReference"
        r.append(OxmlElement("w:commentReference", attrs={qn("w:id"): str(comment_id)}))
        return r


class CT_Br(BaseOxmlElement):
    """`w:br`, a line, page or column break."""

    type = OptionalAttribute("w:type", ST_BrType, default="textWrapping")
    clear = OptionalAttribute("w:clear", ST_BrClear)

    def __str__(self):
        return "\n" if self.type == "textWrapping" else ""


class CT_Cr(BaseOxmlElement):
    """`w:cr`."""

    def __str__(self):
        return "\n"


class CT_NoBreakHyphen(BaseOxmlElement):
    """`w:noBreakHyphen`."""

    def __str__(self):
        return "-"


class CT_PTab(BaseOxmlElement):
    """`w:ptab`, a tab to a fixed place."""

    def __str__(self):
        return "\t"


class CT_Text(BaseOxmlElement):
    """`w:t`."""

    def __str__(self):
        return self.text or ""


class _RunContentAppender:
    """Adds text to a run as `w:t`, `w:tab` and `w:br`."""

    def __init__(self, r):
        self._r = r
        self._bfr = []

    @classmethod
    def append_to_run_from_text(cls, r, text):
        cls(r).add_text(text)

    def add_text(self, text):
        for char in text:
            self.add_char(char)
        self.flush()

    def add_char(self, char):
        if char == "\t":
            self.flush()
            self._r.add_tab()
        elif char in "\r\n":
            self.flush()
            self._r.add_br()
        else:
            self._bfr.append(char)

    def flush(self):
        text = "".join(self._bfr)
        if text:
            self._r.add_t(text)
        self._bfr.clear()
