"""One style."""

from .._proxy import through
from ..enum.style import WD_STYLE_TYPE
from ..shared import ElementProxy
from ..text.font import Font
from ..text.parfmt import ParagraphFormat
from . import BabelFish


def StyleFactory(style_elm):
    """The object for a `w:style`, by its type."""
    kinds = {
        WD_STYLE_TYPE.PARAGRAPH: ParagraphStyle,
        WD_STYLE_TYPE.CHARACTER: CharacterStyle,
        WD_STYLE_TYPE.TABLE: _TableStyle,
        WD_STYLE_TYPE.LIST: _NumberingStyle,
    }
    return kinds[style_elm.type](style_elm)


class BaseStyle(ElementProxy):
    """What all styles have."""

    def __init__(self, style_elm):
        super().__init__(style_elm)
        self._style_elm = style_elm

    @property
    def builtin(self):
        """Whether the style is one of Word's own."""
        return not self._element.customStyle

    def delete(self):
        """Removes the style; what uses it falls back to the default."""
        self._element.delete()
        self._element = None

    hidden = through("_element", "semiHidden_val", "Whether the style is hidden.")
    locked = through("_element", "locked_val", "Whether the style is locked.")
    priority = through("_element", "uiPriority_val", "The place in the list of styles, or None.")
    quick_style = through("_element", "qFormat_val", "Whether the style is in the gallery.")
    unhide_when_used = through("_element", "unhideWhenUsed_val", "Whether the style shows once it is used.")

    @property
    def name(self):
        name = self._element.name_val
        return None if name is None else BabelFish.internal2ui(name)

    @name.setter
    def name(self, value):
        self._element.name_val = value

    @property
    def style_id(self):
        """The id that paragraphs, runs and tables refer to."""
        return self._style_elm.styleId

    @style_id.setter
    def style_id(self, value):
        self._element.styleId = value

    @property
    def type(self):
        """A member of `WD_STYLE_TYPE`."""
        kind = self._style_elm.type
        return WD_STYLE_TYPE.PARAGRAPH if kind is None else kind


class CharacterStyle(BaseStyle):
    """A style for runs."""

    @property
    def base_style(self):
        """The style this one starts from, or None."""
        e = self._element.base_style
        return None if e is None else StyleFactory(e)

    @base_style.setter
    def base_style(self, style):
        self._element.basedOn_val = None if style is None else style.style_id

    @property
    def font(self):
        return Font(self._element)


_CharacterStyle = CharacterStyle


class ParagraphStyle(CharacterStyle):
    """A style for paragraphs."""

    def __repr__(self):
        return "_ParagraphStyle('%s') id: %s" % (self.name, id(self))

    @property
    def next_paragraph_style(self):
        """The style of a new paragraph after one with this style."""
        e = self._element.next_style
        if e is None or e.type != WD_STYLE_TYPE.PARAGRAPH:
            return self
        return StyleFactory(e)

    @next_paragraph_style.setter
    def next_paragraph_style(self, style):
        if style is None or style.style_id == self.style_id:
            self._element._remove_next()
        else:
            self._element.get_or_add_next().val = style.style_id

    @property
    def paragraph_format(self):
        return ParagraphFormat(self._element)


_ParagraphStyle = ParagraphStyle


class _TableStyle(ParagraphStyle):
    """A style for tables."""

    def __repr__(self):
        return "_TableStyle('%s') id: %s" % (self.name, id(self))


class _NumberingStyle(BaseStyle):
    """A style for lists."""
