"""Paragraphs."""

from .._proxy import through
from ..enum.style import WD_STYLE_TYPE
from ..oxml.text.run import CT_R
from ..shared import StoryChild
from .hyperlink import Hyperlink
from .pagebreak import RenderedPageBreak
from .parfmt import ParagraphFormat
from .run import Run


class Paragraph(StoryChild):
    """A paragraph."""

    def __init__(self, p, parent):
        self._parent = parent
        self._p = self._element = p

    def add_run(self, text=None, style=None):
        """Adds a run at the end. A tab in `text` becomes a tab and a line break a line break."""
        run = Run(self._p.add_r(), self)
        if text:
            run.text = text
        if style:
            run.style = style
        return run

    alignment = through("_p", "alignment", "A member of `WD_ALIGN_PARAGRAPH`, or None for what the style says.")

    def clear(self):
        """Removes the content and keeps the formatting."""
        self._p.clear_content()
        return self

    @property
    def contains_page_break(self):
        return bool(self._p.lastRenderedPageBreaks)

    @property
    def hyperlinks(self):
        return [Hyperlink(e, self) for e in self._p.hyperlink_lst]

    def insert_paragraph_before(self, text=None, style=None):
        paragraph = self._insert_paragraph_before()
        if text:
            paragraph.add_run(text)
        if style is not None:
            paragraph.style = style
        return paragraph

    def iter_inner_content(self):
        """The runs and links in order."""
        for e in self._p.inner_content_elements:
            yield Run(e, self) if isinstance(e, CT_R) else Hyperlink(e, self)

    @property
    def paragraph_format(self):
        return ParagraphFormat(self._element)

    @property
    def rendered_page_breaks(self):
        return [RenderedPageBreak(e, self) for e in self._p.lastRenderedPageBreaks]

    @property
    def runs(self):
        """The runs, without those in links."""
        return [Run(r, self) for r in self._p.r_lst]

    @property
    def style(self):
        """The style of the paragraph; assign a style, its name or None."""
        return self.part.get_style(self._p.style, WD_STYLE_TYPE.PARAGRAPH)

    @style.setter
    def style(self, style_or_name):
        self._p.style = self.part.get_style_id(style_or_name, WD_STYLE_TYPE.PARAGRAPH)

    @property
    def text(self):
        """The text of the runs and links. Assigning replaces them with one run."""
        return self._p.text

    @text.setter
    def text(self, text):
        self.clear()
        self.add_run(text)

    def _insert_paragraph_before(self):
        return Paragraph(self._p.add_p_before(), self._parent)
