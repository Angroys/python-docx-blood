"""Runs: pieces of a paragraph with the same formatting."""

from .._proxy import through
from ..drawing import Drawing
from ..enum.style import WD_STYLE_TYPE
from ..enum.text import WD_BREAK
from ..oxml.drawing import CT_Drawing
from ..oxml.text.pagebreak import CT_LastRenderedPageBreak
from ..shape import InlineShape
from ..shared import StoryChild
from .font import Font
from .pagebreak import RenderedPageBreak

# The type of a break, and the side on which it clears a picture.
_BREAKS = {
    WD_BREAK.LINE: (None, None),
    WD_BREAK.PAGE: ("page", None),
    WD_BREAK.COLUMN: ("column", None),
    WD_BREAK.LINE_CLEAR_LEFT: ("textWrapping", "left"),
    WD_BREAK.LINE_CLEAR_RIGHT: ("textWrapping", "right"),
    WD_BREAK.LINE_CLEAR_ALL: ("textWrapping", "all"),
}


class Run(StoryChild):
    """A run. Its properties are None for what the style says."""

    def __init__(self, r, parent):
        self._parent = parent
        self._r = self._element = self.element = r

    def add_break(self, break_type=WD_BREAK.LINE):
        """Adds a line, page or column break."""
        type_, clear = _BREAKS[break_type]
        br = self._r.add_br()
        if type_ is not None:
            br.type = type_
        if clear is not None:
            br.clear = clear

    def add_picture(self, image_path_or_stream, width=None, height=None):
        """Adds a picture. With one of `width` and `height` it keeps its proportions."""
        inline = self.part.new_pic_inline(image_path_or_stream, width, height)
        self._r.add_drawing(inline)
        return InlineShape(inline)

    def add_tab(self):
        self._r.add_tab()

    def add_text(self, text):
        """Adds text as it is, without turning tabs and line breaks into elements."""
        return _Text(self._r.add_t(text))

    bold = through("font", "bold", "Bold.")
    italic = through("font", "italic", "Italic.")
    underline = through("font", "underline", "True, False, or a member of `WD_UNDERLINE`.")

    def clear(self):
        """Removes the content and keeps the formatting."""
        self._r.clear_content()
        return self

    @property
    def contains_page_break(self):
        return bool(self._r.lastRenderedPageBreaks)

    @property
    def font(self):
        return Font(self._element)

    def iter_inner_content(self):
        """Text, drawings and page breaks in order."""
        for item in self._r.inner_content_items:
            if isinstance(item, str):
                yield item
            elif isinstance(item, CT_LastRenderedPageBreak):
                yield RenderedPageBreak(item, self)
            elif isinstance(item, CT_Drawing):
                yield Drawing(item, self)

    def mark_comment_range(self, last_run, comment_id):
        """Puts a comment on everything from this run to another."""
        self._r.insert_comment_range_start_above(comment_id)
        last_run._r.insert_comment_range_end_and_reference_below(comment_id)

    @property
    def style(self):
        """The style of the run; assign a style, its name or None."""
        return self.part.get_style(self._r.style, WD_STYLE_TYPE.CHARACTER)

    @style.setter
    def style(self, style_or_name):
        self._r.style = self.part.get_style_id(style_or_name, WD_STYLE_TYPE.CHARACTER)

    text = through("_r", "text", "The text; a tab is `\\t` and a line break `\\n`.")


class _Text:
    """Text that was added to a run."""

    def __init__(self, t_elm):
        self._t = t_elm
