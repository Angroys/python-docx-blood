"""What the body, table cells, headers, footers and comments share: they hold paragraphs and tables."""

from .oxml.table import CT_Tbl
from .oxml.text.paragraph import CT_P
from .shared import StoryChild
from .text.paragraph import Paragraph


class BlockItemContainer(StoryChild):
    def __init__(self, element, parent):
        super().__init__(parent)
        self._element = element

    def add_paragraph(self, text="", style=None):
        """Adds a paragraph at the end. A tab in `text` becomes a tab and a line break a line break."""
        paragraph = self._add_paragraph()
        if text:
            paragraph.add_run(text)
        if style is not None:
            paragraph.style = style
        return paragraph

    def add_table(self, rows, cols, width):
        """Adds a table; `width` is shared by the columns."""
        from .table import Table

        tbl = CT_Tbl.new_tbl(rows, cols, width)
        self._element._insert_tbl(tbl)
        return Table(tbl, self)

    def iter_inner_content(self):
        """The paragraphs and tables in order."""
        from .table import Table

        for e in self._element.inner_content_elements:
            yield Paragraph(e, self) if isinstance(e, CT_P) else Table(e, self)

    @property
    def paragraphs(self):
        """The paragraphs, without those in tables."""
        return [Paragraph(p, self) for p in self._element.p_lst]

    @property
    def tables(self):
        """The tables, without those in tables."""
        from .table import Table

        return [Table(tbl, self) for tbl in self._element.tbl_lst]

    def _add_paragraph(self):
        return Paragraph(self._element.add_p(), self)
