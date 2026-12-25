"""The document."""

from .blkcntnr import BlockItemContainer
from .enum.section import WD_SECTION
from .enum.text import WD_BREAK
from .section import Section, Sections
from .shared import ElementProxy, Emu, Inches
from .text.run import Run


class Document(ElementProxy):
    """A Word document. `docx_blood.Document()` opens or makes one."""

    def __init__(self, element, part):
        super().__init__(element)
        self._element = element
        self._part = part
        self.__body = None

    def add_comment(self, runs, text="", author="", initials=""):
        """Adds a comment on a run, or on everything from the first to the last of some runs."""
        if isinstance(runs, Run):
            runs = [runs]
        first, last = runs[0], runs[-1]
        comment = self.comments.add_comment(text=text, author=author, initials=initials)
        first.mark_comment_range(last, comment.comment_id)
        return comment

    def add_heading(self, text="", level=1):
        """Adds a heading; level 0 is the title."""
        if not 0 <= level <= 9:
            raise ValueError("level must be in range 0-9, got %d" % level)
        return self.add_paragraph(text, "Title" if level == 0 else "Heading %d" % level)

    def add_page_break(self):
        paragraph = self.add_paragraph()
        paragraph.add_run().add_break(WD_BREAK.PAGE)
        return paragraph

    def add_paragraph(self, text="", style=None):
        return self._body.add_paragraph(text, style)

    def add_picture(self, image_path_or_stream, width=None, height=None):
        """Adds a picture in a paragraph of its own. With one of `width` and `height` it keeps its proportions."""
        return self.add_paragraph().add_run().add_picture(image_path_or_stream, width, height)

    def add_section(self, start_type=WD_SECTION.NEW_PAGE):
        """Starts a new section with the page settings of the last one."""
        sectPr = self._element.body.add_section_break()
        sectPr.start_type = start_type
        return Section(sectPr, self._part)

    def add_table(self, rows, cols, style=None):
        """Adds a table as wide as the text."""
        table = self._body.add_table(rows, cols, self._block_width)
        table.style = style
        return table

    @property
    def comments(self):
        return self._part.comments

    @property
    def core_properties(self):
        return self._part.core_properties

    @property
    def inline_shapes(self):
        return self._part.inline_shapes

    def iter_inner_content(self):
        return self._body.iter_inner_content()

    @property
    def paragraphs(self):
        return self._body.paragraphs

    @property
    def part(self):
        return self._part

    def save(self, path_or_stream):
        self._part.save(path_or_stream)

    @property
    def sections(self):
        return Sections(self._element, self._part)

    @property
    def settings(self):
        return self._part.settings

    @property
    def styles(self):
        return self._part.styles

    @property
    def tables(self):
        return self._body.tables

    @property
    def _block_width(self):
        """The width between the margins of the last section."""
        section = self.sections[-1]
        width = section.page_width or Inches(8.5)
        left = section.left_margin or Inches(1)
        right = section.right_margin or Inches(1)
        return Emu(width - left - right)

    @property
    def _body(self):
        if self.__body is None:
            self.__body = _Body(self._element.body, self)
        return self.__body


class _Body(BlockItemContainer):
    """The body of the document."""

    def __init__(self, body_elm, parent):
        super().__init__(body_elm, parent)
        self._body = body_elm

    def clear_content(self):
        """Removes everything but the settings of the last section."""
        self._body.clear_content()
        return self
